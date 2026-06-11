from datetime import datetime

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.spread_simulation import RegionAdjacency, SpreadSimulation
from app.models.disease import Disease
from app.models.sensor import SensorDevice, SensorReading
from app.core.exceptions import NotFoundException


class SpreadSimulator:
    """SIR-like model adapted for crop disease spread between regions."""

    def __init__(self, transmission_rate: float = 0.3, recovery_rate: float = 0.1):
        self.transmission_rate = transmission_rate
        self.recovery_rate = recovery_rate

    async def simulate(
        self, db: AsyncSession, disease_id: int, source_region: str,
        days: int = 14, wind_factor: float = 1.0, humidity_factor: float = 1.0
    ) -> dict:
        disease_result = await db.execute(select(Disease).where(Disease.id == disease_id))
        disease = disease_result.scalar_one_or_none()
        if not disease:
            raise NotFoundException("Disease not found")

        adjacency_result = await db.execute(
            select(RegionAdjacency).where(
                (RegionAdjacency.region_a == source_region) |
                (RegionAdjacency.region_b == source_region)
            )
        )
        adjacencies = list(adjacency_result.scalars().all())

        all_regions = {source_region}
        for adj in adjacencies:
            all_regions.add(adj.region_a)
            all_regions.add(adj.region_b)

        adj_graph = {}
        for adj in adjacencies:
            adj_graph.setdefault(adj.region_a, []).append((adj.region_b, adj.distance_km, adj.connectivity_weight))
            adj_graph.setdefault(adj.region_b, []).append((adj.region_a, adj.distance_km, adj.connectivity_weight))

        spread_vector = disease.spread_vector or "wind"
        base_rate = self.transmission_rate
        if "wind" in spread_vector:
            base_rate *= wind_factor
        if humidity_factor > 1.0 and "真菌" in disease.category:
            base_rate *= humidity_factor

        state = {r: {"S": 1.0, "I": 0.0, "R": 0.0} for r in all_regions}
        state[source_region] = {"S": 0.5, "I": 0.5, "R": 0.0}

        timeline = {}
        for day in range(1, days + 1):
            new_state = {}
            for region in all_regions:
                s, i, r = state[region]["S"], state[region]["I"], state[region]["R"]

                external_pressure = 0.0
                for neighbor, dist, weight in adj_graph.get(region, []):
                    neighbor_i = state[neighbor]["I"]
                    distance_decay = max(0.1, 1.0 - dist / 500.0)
                    external_pressure += neighbor_i * distance_decay * weight * base_rate * 0.3

                new_infections = min(s, base_rate * s * i + external_pressure * s)
                new_recoveries = self.recovery_rate * i

                new_s = max(0, s - new_infections)
                new_i = max(0, min(1.0, i + new_infections - new_recoveries))
                new_r = min(1.0, r + new_recoveries)

                new_state[region] = {"S": round(new_s, 4), "I": round(new_i, 4), "R": round(new_r, 4)}

            state = new_state
            timeline[str(day)] = {r: round(state[r]["I"], 4) for r in all_regions}

        return {
            "disease_name": disease.name,
            "source_region": source_region,
            "days": days,
            "timeline": timeline,
            "final_state": {r: state[r] for r in all_regions},
        }

    def generate_recommendations(self, simulation_result: dict, disease: Disease) -> list[dict]:
        recommendations = []
        final_day = str(simulation_result["days"])
        risk_map = simulation_result["timeline"].get(final_day, {})

        for region, risk in risk_map.items():
            if risk > 0.3:
                level = "urgent" if risk > 0.7 else "high" if risk > 0.5 else "moderate"
                recommendations.append({
                    "region": region,
                    "risk_level": risk,
                    "priority": level,
                    "actions": [
                        f"加强{disease.name}监测频率",
                        disease.prevention if disease.prevention else "采取预防性防治措施",
                        f"建议使用: {disease.treatment}" if disease.treatment else "咨询专家制定防治方案",
                    ],
                })

        recommendations.sort(key=lambda x: x["risk_level"], reverse=True)
        return recommendations


async def run_simulation(
    db: AsyncSession, disease_id: int, source_region: str,
    user_id: int, days: int = 14, params: dict | None = None
) -> SpreadSimulation:
    simulator = SpreadSimulator()
    sim_params = params or {}

    result = simulator.simulate.__wrapped__ if hasattr(simulator.simulate, '__wrapped__') else None
    timeline_result = await simulator.simulate(
        db, disease_id, source_region, days,
        wind_factor=sim_params.get("wind_factor", 1.0),
        humidity_factor=sim_params.get("humidity_factor", 1.0),
    )

    disease_result = await db.execute(select(Disease).where(Disease.id == disease_id))
    disease = disease_result.scalar_one_or_none()
    recommendations = simulator.generate_recommendations(timeline_result, disease) if disease else []

    simulation = SpreadSimulation(
        disease_id=disease_id,
        source_region=source_region,
        simulation_params={"days": days, **sim_params},
        result_timeline=timeline_result["timeline"],
        prevention_recommendations=recommendations,
        created_by=user_id,
    )
    db.add(simulation)
    await db.flush()
    await db.refresh(simulation)
    return simulation


async def get_simulation(db: AsyncSession, simulation_id: int) -> SpreadSimulation:
    result = await db.execute(
        select(SpreadSimulation).where(SpreadSimulation.id == simulation_id)
    )
    sim = result.scalar_one_or_none()
    if not sim:
        raise NotFoundException("Simulation not found")
    return sim


async def list_simulations(db: AsyncSession, page: int = 1, page_size: int = 20) -> tuple[list[SpreadSimulation], int]:
    total = (await db.execute(select(func.count()).select_from(SpreadSimulation))).scalar()
    result = await db.execute(
        select(SpreadSimulation).order_by(SpreadSimulation.created_at.desc())
        .offset((page - 1) * page_size).limit(page_size)
    )
    return list(result.scalars().all()), total
