from playwright.sync_api import Playwright, sync_playwright


def run(playwright: Playwright) -> None:
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    page.goto("http://redacted/Biblivre5/")
    page.get_by_role("textbox", name="User").click()
    page.get_by_role("textbox", name="User").fill("admin")
    page.get_by_role("textbox", name="Password").click()
    page.get_by_role("textbox", name="Password").fill("abracadabra")
    page.get_by_role("button", name="Login").click()
    page.goto("http://xsxscdd/Biblivre5/?action=cataloging_bibliographic")
    page.get_by_text("New record").click()
    page.get_by_role("group", name="Information about patent").locator(
        'input[name="a"]'
    ).click()
    page.get_by_role("group", name="Information about patent").locator(
        'input[name="b"]'
    ).click()
    page.get_by_role("group", name="Information about patent").locator(
        'input[name="c"]'
    ).click()
    page.get_by_role("group", name="Information about patent").locator(
        'input[name="d"]'
    ).click()
    page.get_by_role("group", name="Information about patent").locator(
        'input[name="e"]'
    ).click()
    page.get_by_role("group", name="Information about patent").locator(
        'input[name="f"]'
    ).click()
    page.get_by_role("group", name="ISBN(020)[ ? ]").locator('input[name="a"]').click()
    page.get_by_role("group", name="ISSN(022)[ ? ]").locator('input[name="a"]').click()
    page.get_by_role("group", name="Cataloging source(040)[ ? ]").locator(
        'input[name="a"]'
    ).click()
    page.get_by_role("group", name="Cataloging source(040)[ ? ]").locator(
        'input[name="b"]'
    ).click()
    page.get_by_role("group", name="Language code(041)[ ? ][").locator(
        'input[name="a"]'
    ).click()
    page.get_by_role("group", name="Language code(041)[ ? ][").locator(
        'input[name="b"]'
    ).click()
    page.get_by_role("group", name="Language code(041)[ ? ][").locator(
        'input[name="h"]'
    ).click()
    page.get_by_role("group", name="Universal Decimal").locator(
        'input[name="2"]'
    ).click()
    page.locator(
        "div:nth-child(9) > .datafield > .subfields > .subfield.repeatable > .value > .finput"
    ).click()
    page.get_by_role("group", name="Dewey Decimal Classification(").locator(
        'input[name="2"]'
    ).click()
    page.locator(
        "div:nth-child(10) > .datafield > .subfields > .subfield.repeatable > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(11) > .datafield > .subfields > div > .value > .finput"
    ).first.click()
    page.get_by_role("group", name="Call number - Location(090").locator(
        'input[name="b"]'
    ).click()
    page.get_by_role("group", name="Call number - Location(090").locator(
        'input[name="c"]'
    ).click()
    page.locator(".finput.autocomplete").first.click()
    page.locator(".finput.autocomplete.autocomplete_authorities").first.click()
    page.get_by_role("group", name="Author - Personal name(100").locator(
        'input[name="b"]'
    ).click()
    page.get_by_role("group", name="Author - Personal name(100").locator(
        'input[name="c"]'
    ).click()
    page.get_by_role("group", name="Author - Personal name(100").locator(
        'input[name="d"]'
    ).click()
    page.get_by_role("group", name="Author - Personal name(100").locator(
        'input[name="q"]'
    ).click()
    page.locator(
        "div:nth-child(14) > .datafield > .subfields > div:nth-child(2) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(14) > .datafield > .subfields > div:nth-child(3) > .value > .finput"
    ).click()
    page.get_by_role("group", name="Author - Collective entity(").locator(
        'input[name="c"]'
    ).click()
    page.get_by_role("group", name="Author - Collective entity(").locator(
        'input[name="d"]'
    ).click()
    page.get_by_role("group", name="Author - Collective entity(").locator(
        'input[name="l"]'
    ).click()
    page.get_by_role("group", name="Author - Collective entity(").locator(
        'input[name="n"]'
    ).click()
    page.locator(
        "div:nth-child(15) > .datafield > .subfields > div:nth-child(2) > .value > .finput"
    ).click()
    page.get_by_role("group", name="Author - Event(111)[ ? ]").locator(
        'input[name="c"]'
    ).click()
    page.get_by_role("group", name="Author - Event(111)[ ? ]").locator(
        'input[name="d"]'
    ).click()
    page.get_by_role("group", name="Author - Event(111)[ ? ]").locator(
        'input[name="e"]'
    ).click()
    page.get_by_role("group", name="Author - Event(111)[ ? ]").locator(
        'input[name="g"]'
    ).click()
    page.get_by_role("group", name="Author - Event(111)[ ? ]").locator(
        'input[name="k"]'
    ).click()
    page.get_by_role("group", name="Author - Event(111)[ ? ]").locator(
        'input[name="n"]'
    ).click()
    page.locator(
        "div:nth-child(16) > .datafield > .subfields > div:nth-child(2) > .value > .finput"
    ).click()
    page.get_by_role("group", name="Anonymous work(130)[ ? ]").locator(
        'input[name="d"]'
    ).click()
    page.get_by_role("group", name="Anonymous work(130)[ ? ]").locator(
        'input[name="f"]'
    ).click()
    page.get_by_role("group", name="Anonymous work(130)[ ? ]").locator(
        'input[name="g"]'
    ).click()
    page.get_by_role("group", name="Anonymous work(130)[ ? ]").locator(
        'input[name="k"]'
    ).click()
    page.get_by_role("group", name="Anonymous work(130)[ ? ]").locator(
        'input[name="l"]'
    ).click()
    page.get_by_role("group", name="Anonymous work(130)[ ? ]").locator(
        'input[name="p"]'
    ).click()
    page.locator(
        "div:nth-child(18) > .datafield > .subfields > div:nth-child(3) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(18) > .datafield > .subfields > div:nth-child(4) > .value > .finput"
    ).click()
    page.get_by_role("group", name="Uniform Title(240)[ ? ]").locator(
        'input[name="f"]'
    ).click()
    page.get_by_role("group", name="Uniform Title(240)[ ? ]").locator(
        'input[name="g"]'
    ).click()
    page.get_by_role("group", name="Uniform Title(240)[ ? ]").locator(
        'input[name="k"]'
    ).click()
    page.get_by_role("group", name="Uniform Title(240)[ ? ]").locator(
        'input[name="l"]'
    ).click()
    page.get_by_role("group", name="Uniform Title(240)[ ? ]").locator(
        'input[name="n"]'
    ).click()
    page.get_by_role("group", name="Uniform Title(240)[ ? ]").locator(
        'input[name="p"]'
    ).click()
    page.locator(
        "div:nth-child(19) > .datafield > .subfields > div:nth-child(3) > .value > .finput"
    ).click()
    page.get_by_role("group", name="Agreed Title for Filing").locator(
        'input[name="f"]'
    ).click()
    page.get_by_role("group", name="Agreed Title for Filing").locator(
        'input[name="g"]'
    ).click()
    page.get_by_role("group", name="Agreed Title for Filing").locator(
        'input[name="k"]'
    ).click()
    page.get_by_role("group", name="Agreed Title for Filing").locator(
        'input[name="l"]'
    ).click()
    page.locator(
        "div:nth-child(20) > .datafield > .subfields > div:nth-child(3) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(20) > .datafield > .subfields > div:nth-child(4) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(20) > .datafield > .subfields > div:nth-child(5) > .value > .finput"
    ).click()
    page.get_by_role("group", name="Title principal(245)[ ? ]").locator(
        'input[name="h"]'
    ).click()
    page.get_by_role("group", name="Title principal(245)[ ? ]").locator(
        'input[name="n"]'
    ).click()
    page.get_by_role("group", name="Title principal(245)[ ? ]").locator(
        'input[name="p"]'
    ).click()
    page.locator(
        "div:nth-child(22) > .datafield > .subfields > div > .value > .finput"
    ).first.click()
    page.locator(
        "div:nth-child(22) > .datafield > .subfields > div:nth-child(2) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(27) > .datafield > .subfields > div > .value > .finput"
    ).first.click()
    page.locator(
        "div:nth-child(27) > .datafield > .subfields > div:nth-child(2) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(27) > .datafield > .subfields > div:nth-child(3) > .value > .finput"
    ).click()
    page.get_by_role("group", name="Publication, edition, etc.(").locator(
        'input[name="e"]'
    ).click()
    page.get_by_role("group", name="Publication, edition, etc.(").locator(
        'input[name="f"]'
    ).click()
    page.get_by_role("group", name="Publication, edition, etc.(").locator(
        'input[name="g"]'
    ).click()
    page.locator(
        "div:nth-child(28) > .datafield > .subfields > div > .value > .finput"
    ).first.click()
    page.locator(
        "div:nth-child(28) > .datafield > .subfields > div:nth-child(2) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(28) > .datafield > .subfields > div:nth-child(3) > .value > .finput"
    ).click()
    page.get_by_role("group", name="Physical description(300)[ ? ]").locator(
        'input[name="e"]'
    ).click()
    page.locator(
        "div:nth-child(36) > .datafield > .subfields > div:nth-child(2) > .value > .finput"
    ).click()
    page.get_by_role("group", name="Serial Indication(490)[ ? ][").locator(
        'input[name="v"]'
    ).click()
    page.locator(
        "div:nth-child(37) > .datafield > .subfields > .subfield > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(38) > .datafield > .subfields > .subfield > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(39) > .datafield > .subfields > .subfield > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(40) > .datafield > .subfields > .subfield > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(41) > .datafield > .subfields > .subfield > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(43) > .datafield > .subfields > div > .value > .finput"
    ).first.click()
    page.get_by_role("group", name="Summary notes(520)[ ? ][").locator(
        'input[name="u"]'
    ).click()
    page.locator(
        "div:nth-child(44) > .datafield > .subfields > .subfield > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(46) > .datafield > .subfields > .subfield > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(47) > .datafield > .subfields > .subfield > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(51) > .datafield > .subfields > .subfield > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(52) > .datafield > .subfields > div > .value > .finput"
    ).first.click()
    page.locator(
        "div:nth-child(52) > .datafield > .subfields > div:nth-child(2) > .value > .finput"
    ).click()
    page.locator(".finput.autocomplete.autocomplete_vocabulary").first.click()
    page.locator(
        "div:nth-child(53) > .datafield > .subfields > div:nth-child(3) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(53) > .datafield > .subfields > div:nth-child(4) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(53) > .datafield > .subfields > div:nth-child(5) > .value > .finput"
    ).click()
    page.get_by_role("group", name="Subject - Personal name(600").locator(
        'input[name="k"]'
    ).click()
    page.get_by_role("group", name="Subject - Personal name(600").locator(
        'input[name="q"]'
    ).click()
    page.get_by_role("group", name="Subject - Personal name(600").locator(
        'input[name="t"]'
    ).click()
    page.get_by_role("group", name="Subject - Personal name(600").locator(
        'input[name="x"]'
    ).click()
    page.get_by_role("group", name="Subject - Personal name(600").locator(
        'input[name="y"]'
    ).click()
    page.get_by_role("group", name="Subject - Personal name(600").locator(
        'input[name="z"]'
    ).click()
    page.locator(
        "div:nth-child(54) > .datafield > .subfields > div:nth-child(2) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(54) > .datafield > .subfields > div:nth-child(3) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(54) > .datafield > .subfields > div:nth-child(4) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(54) > .datafield > .subfields > div:nth-child(5) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(54) > .datafield > .subfields > div:nth-child(6) > .value > .finput"
    ).click()
    page.get_by_role("group", name="Subject - Collective Entity(").locator(
        'input[name="k"]'
    ).click()
    page.get_by_role("group", name="Subject - Collective Entity(").locator(
        'input[name="l"]'
    ).click()
    page.get_by_role("group", name="Subject - Collective Entity(").locator(
        'input[name="n"]'
    ).click()
    page.get_by_role("group", name="Subject - Collective Entity(").locator(
        'input[name="t"]'
    ).click()
    page.get_by_role("group", name="Subject - Collective Entity(").locator(
        'input[name="x"]'
    ).click()
    page.get_by_role("group", name="Subject - Collective Entity(").locator(
        'input[name="y"]'
    ).click()
    page.get_by_role("group", name="Subject - Collective Entity(").locator(
        'input[name="z"]'
    ).click()
    page.locator(
        "div:nth-child(55) > .datafield > .subfields > div:nth-child(2) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(55) > .datafield > .subfields > div:nth-child(3) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(55) > .datafield > .subfields > div:nth-child(4) > .value > .finput"
    ).click()
    page.get_by_role("group", name="Subject - Event(611)[ ? ][").locator(
        'input[name="e"]'
    ).click()
    page.locator(
        "div:nth-child(55) > .datafield > .subfields > div:nth-child(6) > .value > .finput"
    ).click()
    page.get_by_role("group", name="Subject - Event(611)[ ? ][").locator(
        'input[name="t"]'
    ).click()
    page.get_by_role("group", name="Subject - Event(611)[ ? ][").locator(
        'input[name="x"]'
    ).click()
    page.get_by_role("group", name="Subject - Event(611)[ ? ][").locator(
        'input[name="y"]'
    ).click()
    page.get_by_role("group", name="Subject - Event(611)[ ? ][").locator(
        'input[name="z"]'
    ).click()
    page.locator(
        "div:nth-child(56) > .datafield > .subfields > div:nth-child(2) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(56) > .datafield > .subfields > div:nth-child(3) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(56) > .datafield > .subfields > div:nth-child(4) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(56) > .datafield > .subfields > div:nth-child(5) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(56) > .datafield > .subfields > div:nth-child(6) > .value > .finput"
    ).click()
    page.get_by_role("group", name="Subject - Uniform title(630").locator(
        'input[name="l"]'
    ).click()
    page.get_by_role("group", name="Subject - Uniform title(630").locator(
        'input[name="p"]'
    ).click()
    page.get_by_role("group", name="Subject - Uniform title(630").locator(
        'input[name="x"]'
    ).click()
    page.get_by_role("group", name="Subject - Uniform title(630").locator(
        'input[name="y"]'
    ).click()
    page.get_by_role("group", name="Subject - Uniform title(630").locator(
        'input[name="z"]'
    ).click()
    page.locator(
        "div:nth-child(57) > .datafield > .subfields > div > .value > .finput"
    ).first.click()
    page.get_by_role("group", name="Subject - Topic(650)[ ? ][").locator(
        'input[name="x"]'
    ).click()
    page.get_by_role("group", name="Subject - Topic(650)[ ? ][").locator(
        'input[name="y"]'
    ).click()
    page.get_by_role("group", name="Subject - Topic(650)[ ? ][").locator(
        'input[name="z"]'
    ).click()
    page.locator(
        "div:nth-child(58) > .datafield > .subfields > div > .value > .finput"
    ).first.click()
    page.get_by_role("group", name="Subject - Geographical name(").locator(
        'input[name="x"]'
    ).click()
    page.get_by_role("group", name="Subject - Geographical name(").locator(
        'input[name="y"]'
    ).click()
    page.locator(
        "div:nth-child(58) > .datafield > .subfields > div:nth-child(4) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(59) > .datafield > .subfields > div:nth-child(3) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(59) > .datafield > .subfields > div:nth-child(4) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(59) > .datafield > .subfields > div:nth-child(5) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(59) > .datafield > .subfields > div:nth-child(6) > .value > .finput"
    ).click()
    page.get_by_text("Relation to the document$e[").click()
    page.locator(
        "div:nth-child(59) > .datafield > .subfields > div:nth-child(7) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(59) > .datafield > .subfields > div:nth-child(8) > .value > .finput"
    ).click()
    page.get_by_role("group", name="Secondary entry - Personal").locator(
        'input[name="q"]'
    ).click()
    page.get_by_role("group", name="Secondary entry - Personal").locator(
        'input[name="t"]'
    ).click()
    page.locator(
        "div:nth-child(60) > .datafield > .subfields > div:nth-child(3) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(60) > .datafield > .subfields > div:nth-child(4) > .value > .finput"
    ).click()
    page.get_by_text("Venue of the event$c").nth(3).click()
    page.locator(
        "div:nth-child(60) > .datafield > .subfields > div:nth-child(5) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(60) > .datafield > .subfields > div:nth-child(6) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(60) > .datafield > .subfields > div:nth-child(7) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(60) > .datafield > .subfields > div:nth-child(8) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(60) > .datafield > .subfields > div:nth-child(9) > .value > .finput"
    ).click()
    page.get_by_role("group", name="Secondary entry - Collective").locator(
        'input[name="t"]'
    ).click()
    page.locator(
        "div:nth-child(61) > .datafield > .subfields > div:nth-child(2) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(61) > .datafield > .subfields > div:nth-child(3) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(61) > .datafield > .subfields > div:nth-child(5) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(61) > .datafield > .subfields > div:nth-child(4) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(61) > .datafield > .subfields > div:nth-child(5) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(61) > .datafield > .subfields > div:nth-child(6) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(61) > .datafield > .subfields > div:nth-child(7) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(61) > .datafield > .subfields > div:nth-child(8) > .value > .finput"
    ).click()
    page.get_by_role("group", name="Secondary entry - Event(711").locator(
        'input[name="t"]'
    ).click()
    page.locator(
        "div:nth-child(62) > .datafield > .subfields > div:nth-child(3) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(62) > .datafield > .subfields > div:nth-child(4) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(62) > .datafield > .subfields > div:nth-child(5) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(62) > .datafield > .subfields > div:nth-child(6) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(62) > .datafield > .subfields > div:nth-child(7) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(62) > .datafield > .subfields > div:nth-child(8) > .value > .finput"
    ).click()
    page.get_by_role("group", name="Secondary entry - Uniform").locator(
        'input[name="p"]'
    ).click()
    page.locator(
        "div:nth-child(62) > .datafield > .subfields > div:nth-child(10) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(62) > .datafield > .subfields > div:nth-child(11) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(62) > .datafield > .subfields > div:nth-child(12) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(63) > .datafield > .subfields > div:nth-child(3) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(63) > .datafield > .subfields > div:nth-child(4) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(63) > .datafield > .subfields > div:nth-child(5) > .value > .finput"
    ).click()
    page.locator(
        "div:nth-child(65) > .datafield > .subfields > div > .value > .finput"
    ).first.click()
    page.locator(
        "div:nth-child(65) > .datafield > .subfields > div:nth-child(2) > .value > .finput"
    ).click()
    page.get_by_role("group", name="Tracking of works through").locator(
        'input[name="u"]'
    ).click()
    page.locator(
        "div:nth-child(65) > .datafield > .subfields > div:nth-child(4) > .value > .finput"
    ).click()
    page.locator('input[name="holding_count"]').click()
    page.locator('input[name="holding_count"]').fill("1")
    page.get_by_text("Save", exact=True).nth(3).click()

    # ---------------------
    context.close()
    browser.close()


with sync_playwright() as playwright:
    run(playwright)
