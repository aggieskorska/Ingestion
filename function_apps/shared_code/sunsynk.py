from datetime import datetime

def serialize_solar_pv(pv):
    return {
        "generated_today": pv.generated_today,
        "generated_total": pv.generated_total,
        "pac": pv.pac,
        "panels": [
            {
                "pv_no": p.pv_no,
                "vpv": p.vpv,
                "ipv": p.ipv,
                "ppv": p.ppv,
                "time": p.time.isoformat()
            }
            for p in pv.pv_iv or []
        ]
    }

def serialize_battery(b):
    return {
        "soc": b.soc,
        "power": b.power,
        "voltage": b.voltage,
        "current": b.current,
        "temp": b.temp,
        "capacity": b.capacity,
        "charge_today": b.charge_today,
        "discharge_today": b.discharge_today,
        "charge_total": b.charge_total,
        "discharge_total": b.discharge_total,
        "status": b.status
    }


def serialize_grid(grid):
    return {
        "pac": grid.pac,
        "qac": grid.qac,
        "fac": grid.fac,
        "pf": grid.pf,
        "status": grid.status,
        "today_import": grid.today_import,
        "today_export": grid.today_export,
        "total_import": grid.total_import,
        "total_export": grid.total_export,
        "vip": [
            {
                "voltage": v.voltage,
                "current": v.current,
                "power": v.power
            }
            for v in grid.vip or []
        ]
    }

def build_payload(grid, battery, solar):
    return {
        "timestamp_utc": datetime.utcnow().isoformat(),
        "grid": serialize_grid(grid),
        "battery": serialize_battery(battery),
        "solar": serialize_solar_pv(solar)
    }
