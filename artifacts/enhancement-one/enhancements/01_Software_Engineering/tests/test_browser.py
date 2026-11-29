"""Opt-in end-to-end check against a running synthetic-data dashboard."""

import os
import pytest

pytestmark = [
    pytest.mark.browser,
    pytest.mark.skipif(
        not os.getenv("RESCUE_BROWSER_URL"),
        reason="No running demo browser test URL supplied",
    ),
]


def test_demo_workflow():
    from playwright.sync_api import sync_playwright, expect

    with sync_playwright() as p:
        options = {"headless": True}
        if os.getenv("RESCUE_BROWSER_EXECUTABLE"):
            options["executable_path"] = os.environ["RESCUE_BROWSER_EXECUTABLE"]
        browser = p.chromium.launch(**options)
        page = browser.new_page(viewport={"width": 1440, "height": 1100})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(os.environ["RESCUE_BROWSER_URL"])
        expect(page.locator("#data-mode")).to_contain_text("DEMO MODE")
        expect(page.locator("#data-status")).to_have_text("12 animals loaded.")

        def select(animal):
            page.locator("#animals tr").filter(
                has=page.locator('td[data-dash-column="animal_id"]', has_text=animal)
            ).locator('input[type="radio"]').check()

        def add():
            page.locator("#add").click()

        def preset(label, count):
            page.get_by_label(label, exact=True).check()
            expect(page.locator("#data-status")).to_have_text(
                f"{count} animals loaded."
            )

        add()
        expect(page.locator("#shortlist-status")).to_contain_text(
            "Select a current visible"
        )
        select("DEMO001")
        add()
        expect(page.locator("#comparison")).to_contain_text("River (DEMO001)")
        expect(page.locator("#animal-map .leaflet-marker-icon")).to_have_count(1)
        add()
        expect(page.locator("#shortlist-status")).to_contain_text("already")
        page.locator(
            '#animals th[data-dash-column="name"] .column-header--sort'
        ).click()
        select("DEMO008")
        add()
        expect(page.locator("#comparison thead th")).to_have_count(3)
        expect(page.locator("#comparison")).to_contain_text("River Two (DEMO008)")
        page.locator("#animal-map .leaflet-marker-icon").click()
        expect(page.locator(".leaflet-popup-content")).to_contain_text("River Two")
        # Native filters must not let a now-hidden selected animal be added.
        name_filter = page.locator(
            '#animals .dash-filter[data-dash-column="name"] input[type="text"]'
        )
        name_filter.fill("Brook")
        name_filter.press("Enter")
        expect(page.locator('#animals td[data-dash-column="animal_id"]')).to_have_count(
            1
        )
        add()
        expect(page.locator("#shortlist-status")).to_contain_text(
            "Select a current visible"
        )
        page.wait_for_function(
            "document.querySelector('#breed-chart .js-plotly-plot').data[0].values.reduce((a,b)=>a+b,0) === 1"
        )
        name_filter.fill("zz-no-match")
        name_filter.press("Enter")
        expect(page.locator("#animal-map")).to_have_text("No animals to map.")
        preset("Water Rescue", 3)
        preset("Mountain or Wilderness Rescue", 3)
        preset("Disaster or Individual Tracking", 4)
        expect(page.locator("#comparison thead th")).to_have_count(3)
        preset("Reset", 12)
        page.locator(
            '#animals th[data-dash-column="breed"] input[type="checkbox"]'
        ).check()
        expect(page.locator('#animals td[data-dash-column="breed"]').first).to_have_css(
            "background-color", "rgb(210, 243, 255)"
        )
        select("DEMO007")
        add()
        expect(page.locator("#comparison thead th")).to_have_count(4)
        expect(page.locator("#comparison")).to_contain_text("Unknown")
        expect(page.locator("#animal-map")).to_contain_text("Location unavailable")
        page.reload()
        expect(page.locator("#comparison thead th")).to_have_count(4)
        other = browser.new_page()
        other.goto(os.environ["RESCUE_BROWSER_URL"])
        expect(other.locator("#comparison")).to_contain_text("Select an animal")
        other.close()
        page.locator("#remove-id").click()
        page.get_by_role("option", name="River Two (DEMO008)", exact=True).click()
        page.locator("#remove").click()
        expect(page.locator("#comparison thead th")).to_have_count(3)
        expect(page.locator("#comparison")).not_to_contain_text("River Two")
        page.locator("#remove").click()
        expect(page.locator("#shortlist-status")).to_contain_text("Choose an animal")
        page.locator("#clear").click()
        expect(page.locator("#comparison")).to_contain_text("Select an animal")
        page.reload()
        expect(page.locator("#comparison")).to_contain_text("Select an animal")
        page.locator("#animals .next-page").click()
        select("DEMO012")
        add()
        expect(page.locator("#comparison")).to_contain_text(
            "Missing Location (DEMO012)"
        )
        expect(page.locator("#animal-map")).to_contain_text("Location unavailable")
        page.locator("#clear").click()
        expect(page.locator("#comparison")).to_contain_text("Select an animal")
        assert not errors
        browser.close()
