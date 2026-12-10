"""Build the review dashboard from the processed construction tables."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "sitio/datos/datos_procesados/csv_indicadores_drive"
OUT = ROOT / "sitio/tableros/para_revision/construccion/construccion.html"
TEMPLATE = Path(__file__).with_name("construccion.template.html")


def read_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, sep=";", decimal=",", encoding="utf-8-sig", dtype=str).fillna("")


def number(value: object) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(str(value).replace(",", "."))
    except (ValueError, TypeError):
        return None


def make_map(path: Path) -> dict[str, str]:
    frame = read_csv(path)
    return {str(row.iloc[1]): str(row.iloc[0]) for _, row in frame.iterrows()}


def build_data() -> dict[str, list[dict[str, object]]]:
    folder = next(DATA.glob("Constru*"))
    dimensions = ROOT / "sitio/datos/datos_procesados/dimensiones/dim_territorio.csv"
    territory = pd.read_csv(dimensions, sep=";", encoding="utf-8-sig", dtype=str).fillna("")
    territory_names = {str(r.iloc[0]).zfill(5): str(r.iloc[1]) for _, r in territory.iterrows()}

    elic = read_csv(folder / "fact_elic.csv")
    elic_maps = {
        "destination": make_map(folder / "tabla_destino.csv"),
        "stratum": make_map(folder / "tabla_estrato.csv"),
        "modality": make_map(folder / "tabla_modalidad.csv"),
        "vis": make_map(folder / "tabla_visnovis.csv"),
    }
    licenses = []
    for row in elic.itertuples(index=False, name=None):
        code = str(row[1]).zfill(5)
        licenses.append({
            "year": int(float(row[0])), "code": code, "municipality": territory_names.get(code, code),
            "destination": elic_maps["destination"].get(str(row[2]), f"Código {row[2]}"),
            "stratum": elic_maps["stratum"].get(str(row[3]), f"Estrato {row[3]}"),
            "modality": elic_maps["modality"].get(str(row[4]), f"Código {row[4]}"),
            "vis": elic_maps["vis"].get(str(row[5]), f"Código {row[5]}"),
            "area_m2": number(row[6]), "housing_units": number(row[7]), "licenses": number(row[8]),
        })

    ceed = read_csv(folder / "fact_ceed.csv")
    ceed_maps = {
        "destination": make_map(folder / "tabla_destino_ceed.csv"),
        "stratum": make_map(folder / "tabla_estrato_ceed.csv"),
        "state": make_map(folder / "tabla_estado_ceed.csv"),
        "movement": make_map(folder / "tabla_cambioest_ceed.csv"),
    }
    buildings = []
    for row in ceed.itertuples(index=False, name=None):
        code = str(row[1]).zfill(5)
        buildings.append({
            "year": int(float(row[0])), "code": code, "municipality": territory_names.get(code, code),
            "destination": ceed_maps["destination"].get(str(row[2]), f"Código {row[2]}"),
            "stratum": ceed_maps["stratum"].get(str(row[3]), f"Estrato {row[3]}"),
            "state": ceed_maps["state"].get(str(row[4]), f"Código {row[4]}"),
            "movement": ceed_maps["movement"].get(str(row[5]), ""),
            "form": str(row[6]), "units": number(row[7]), "area_m2": number(row[8]),
        })

    icoced_path = folder / "icoced.csv"
    icoced_frame = read_csv(icoced_path)
    index_rows = []
    for row in icoced_frame.itertuples(index=False, name=None):
        index_rows.append({
            "year": int(float(row[0])), "month": int(float(row[1])), "domain": str(row[2]),
            "index": number(row[3]), "date": str(row[4]),
        })
    domain_labels = {str(r["domain"]).replace("_", " ").rstrip("*").strip(): str(r["domain"]) for r in index_rows}

    detail_frame = pd.read_excel(folder / "ICOCED_.xlsx", dtype=object).fillna("")
    details = []
    for row in detail_frame.itertuples(index=False, name=None):
        details.append({
            "domain_code": str(row[0]), "domain": domain_labels.get(str(row[1]).replace("_", " ").rstrip("*").strip(), str(row[1])), "group": str(row[2]),
            "input": str(row[3]), "weight": number(row[4]), "index": number(row[5]),
            "annual": number(row[6]), "month": int(float(row[7])), "year": int(float(row[8])),
        })
    return {"licenses": licenses, "buildings": buildings, "index": index_rows, "costDetails": details}


def header() -> str:
    source = (ROOT / "sitio/kit_diseno_bolivar_en_cifras/cabecera.html").read_text(encoding="utf-8")
    # The kit header is relative to sitio/kit_diseno_bolivar_en_cifras.
    source = source.replace("../../Bolivar-en-Cifras.html.html", "../../../../Bolivar-en-Cifras.html.html")
    source = source.replace("../tableros/", "../../../tableros/")
    return source


def main() -> None:
    payload = build_data()
    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    data = data.replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    template = TEMPLATE.read_text(encoding="utf-8")
    page = template.replace("__DATA__", data).replace("__HEADER__", header())
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(page, encoding="utf-8", newline="\n")
    print(f"Dashboard generado: {OUT}")
    print(f"ELIC: {len(payload['licenses']):,} registros · CEED: {len(payload['buildings']):,} · ICOCED detalle: {len(payload['costDetails']):,}")


if __name__ == "__main__":
    main()
