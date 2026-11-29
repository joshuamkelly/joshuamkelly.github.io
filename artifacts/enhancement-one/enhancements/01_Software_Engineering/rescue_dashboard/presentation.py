"""Dashboard components built from validated animal records."""

from dash import dcc, html
import dash_leaflet as dl
from .domain import FIELDS, breed_counts, coordinates, display


def chart(rows):
    counts = breed_counts(rows)
    figure = {
        "data": (
            [{"type": "pie", "labels": list(counts), "values": list(counts.values())}]
            if counts
            else []
        ),
        "layout": {"title": {"text": "Breed distribution"}, "height": 350},
    }
    if not counts:
        figure["layout"]["annotations"] = [
            {"text": "No animals match the current filters.", "showarrow": False}
        ]
    return figure


def animal_map(rows, selected):
    if not rows:
        return html.P("No animals to map.")
    row = next((r for r in rows if r["id"] == selected), None)
    if row is None:
        return html.P("Select a visible animal to display its location.")
    position = coordinates(row)
    if position is None:
        return html.P("Location unavailable for the selected animal.")
    return dl.Map(
        center=position,
        zoom=11,
        style={"height": "350px", "width": "100%"},
        children=[
            dl.TileLayer(),
            dl.Marker(
                position=position,
                children=[
                    dl.Tooltip(display(row.get("name"))),
                    dl.Popup(
                        f"{display(row.get('name'))}: {display(row.get('breed'))}"
                    ),
                ],
            ),
        ],
    )


def comparison(ids, records):
    if not ids:
        return html.P("Select an animal in the table, then click Add to comparison.")
    fields = [k for k in FIELDS if not k.startswith("location_")]
    return html.Table(
        [
            html.Thead(
                html.Tr(
                    [html.Th("Attribute")]
                    + [
                        html.Th(
                            f"{display(records[k].get('name'))} ({display(records[k].get('animal_id'))})"
                        )
                        for k in ids
                    ]
                )
            ),
            html.Tbody(
                [
                    html.Tr(
                        [html.Th(FIELDS[f])]
                        + [html.Td(display(records[k].get(f))) for k in ids]
                    )
                    for f in fields
                ]
            ),
        ],
        style={"borderCollapse": "collapse", "width": "100%"},
    )
