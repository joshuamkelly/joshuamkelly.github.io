"""Thin callbacks. Browser-provided IDs are resolved against server-side data."""

from dash import Input, Output, State, ctx
from .domain import clean_ids, display, matches, update_shortlist
from .repository import DataUnavailable
from .presentation import animal_map, chart, comparison


def load_table(repository, category):
    try:
        rows = repository.read(category)
        return rows, (
            f"{len(rows)} animals loaded."
            if rows
            else "No animals match this rescue category."
        )
    except (DataUnavailable, ValueError) as exc:
        return [], str(exc)


def process_shortlist(
    repository, action, stored, selected, visible, category, remove_id
):
    if action == "clear":
        return [], "Shortlist cleared.", comparison([], {}), []
    try:
        records = {r["id"]: r for r in repository.read("all")}
        # The collection is the permitted record scope in this local, read-only app.
        visible = {
            r.get("id")
            for r in (visible or [])
            if isinstance(r, dict) and isinstance(r.get("id"), str)
        }
        eligible = {
            k for k, r in records.items() if k in visible and matches(r, category)
        }
        candidate = (
            selected[0] if isinstance(selected, list) and len(selected) == 1 else None
        )
        ids, message = update_shortlist(
            action,
            stored,
            remove_id if action == "remove" else candidate,
            records,
            eligible,
        )
        options = [
            {
                "label": f"{display(records[k].get('name'))} ({display(records[k].get('animal_id'))})",
                "value": k,
            }
            for k in ids
        ]
        return ids, message, comparison(ids, records), options
    except (DataUnavailable, ValueError) as exc:
        # Keep IDs for recovery, but do not display stale comparison attributes.
        ids = clean_ids(stored)
        if action == "remove" and remove_id in ids:
            ids.remove(remove_id)
        return (
            ids,
            str(exc),
            "Comparison unavailable until data can be reloaded.",
            [{"label": k, "value": k} for k in ids],
        )


def register_callbacks(app, repository):
    @app.callback(
        Output("animals", "data"),
        Output("data-status", "children"),
        Output("animals", "selected_rows"),
        Output("animals", "selected_row_ids"),
        Output("animals", "page_current"),
        Output("animals", "filter_query"),
        Output("animals", "sort_by"),
        Input("rescue", "value"),
        Input("reload", "n_clicks"),
    )
    def refresh(category, _):
        rows, message = load_table(repository, category)
        return rows, message, [], [], 0, "", []

    @app.callback(
        Output("breed-chart", "figure"),
        Output("animal-map", "children"),
        Input("animals", "derived_virtual_data"),
        Input("animals", "selected_row_ids"),
        State("animals", "data"),
    )
    def visuals(visible, selected, data):
        rows = data if visible is None else visible
        selected_id = selected[0] if selected and len(selected) == 1 else None
        return chart(rows or []), animal_map(rows or [], selected_id)

    @app.callback(
        Output("animals", "style_data_conditional"),
        Input("animals", "selected_columns"),
    )
    def highlight(columns):
        return [
            {"if": {"column_id": key}, "backgroundColor": "#D2F3FF"}
            for key in (columns or [])
        ]

    @app.callback(
        Output("shortlist", "data"),
        Output("shortlist-status", "children"),
        Output("comparison", "children"),
        Output("remove-id", "options"),
        Output("remove-id", "value"),
        Input("add", "n_clicks"),
        Input("remove", "n_clicks"),
        Input("clear", "n_clicks"),
        Input("animals", "data"),
        State("shortlist", "data"),
        State("animals", "selected_row_ids"),
        State("animals", "derived_virtual_data"),
        State("rescue", "value"),
        State("remove-id", "value"),
    )
    def shortlist(
        _add, _remove, _clear, data, stored, selected, visible, category, remove_id
    ):
        action = (
            ctx.triggered_id
            if ctx.triggered_id in ("add", "remove", "clear")
            else "refresh"
        )
        result = process_shortlist(
            repository,
            action,
            stored,
            selected,
            data if visible is None else visible,
            category,
            remove_id,
        )
        return (*result, None)
