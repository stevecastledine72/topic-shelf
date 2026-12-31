"""One or more tests for each check in specs/1-save-a-link/spec.md."""
import re
from urllib.parse import urlsplit

import pytest
from conftest import BASE_URL, entries, open_shelf, save, topics
from playwright.sync_api import expect

BLOCK_SAVING = "void (Storage.prototype.setItem = () => { throw new DOMException('full', 'QuotaExceededError') })"


def test_c1_an_empty_shelf_says_what_to_do_first(shelf):
    expect(shelf.get_by_text("Save your first link")).to_be_visible()
    expect(topics(shelf)).to_have_count(0)


def test_c2_saving_opens_the_topic_and_shows_the_entry_with_todays_date(shelf):
    save(shelf)
    expect(shelf.get_by_role("heading", name="Data AI")).to_be_visible()
    expect(entries(shelf)).to_have_count(1)
    entry = entries(shelf).first
    expect(entry).to_contain_text("What I learned")
    expect(entry).to_contain_text("5 January 2027")
    link = entry.get_by_role("link")
    expect(link).to_have_attribute("href", "https://example.com/one")
    expect(link).to_have_attribute("target", "_blank")
    expect(shelf.get_by_text("Save your first link")).to_be_hidden()


def test_c3_the_newest_entry_comes_first(shelf):
    save(shelf, "https://example.com/one", note="First note")
    save(shelf, "https://example.com/two", note="Second note")
    expect(entries(shelf)).to_have_count(2)
    expect(entries(shelf).nth(0)).to_contain_text("Second note")
    expect(entries(shelf).nth(1)).to_contain_text("First note")


def test_c4_switching_topics_shows_only_that_topic_and_its_count(shelf):
    save(shelf, "https://example.com/a", "Cooking", "Salt early")
    save(shelf, "https://example.com/b", "Data AI", "Clean first")
    save(shelf, "https://example.com/c", "Data AI", "Then model")
    expect(topics(shelf).filter(has_text="Cooking")).to_contain_text("1 link")
    expect(topics(shelf).filter(has_text="Data AI")).to_contain_text("2 links")
    topics(shelf).filter(has_text="Cooking").click()
    expect(entries(shelf)).to_have_count(1)
    expect(entries(shelf).first).to_contain_text("Salt early")


def test_c5_everything_is_still_there_after_closing_the_page(shelf, context):
    save(shelf)
    shelf.close()
    again = open_shelf(context)
    topics(again).filter(has_text="Data AI").click()
    expect(entries(again).first).to_contain_text("What I learned")


def test_c6_spelling_a_topic_differently_does_not_make_a_second_one(shelf):
    save(shelf, "https://example.com/one", "Data AI")
    save(shelf, "https://example.com/two", " data ai ")
    expect(topics(shelf)).to_have_count(1)
    expect(topics(shelf).first).to_contain_text("Data AI")
    expect(entries(shelf)).to_have_count(2)


@pytest.mark.parametrize("first, second", [("Data AI", "data  ai"), ("Caf\u00e9", "Cafe\u0301")])
def test_c6_topics_that_look_the_same_are_the_same(shelf, first, second):
    save(shelf, "https://example.com/one", first)
    save(shelf, "https://example.com/two", second)
    expect(topics(shelf)).to_have_count(1)


def test_c7_the_page_says_where_notes_are_kept_and_what_deletes_them(shelf):
    expect(shelf.get_by_text("only in this browser")).to_be_visible()
    expect(shelf.get_by_text("Clearing its data deletes them")).to_be_visible()


def test_c8_nothing_typed_is_sent_anywhere(context):
    requests = []
    context.on("request", lambda request: requests.append(request))
    page = open_shelf(context)
    page.wait_for_load_state("networkidle")
    assert {urlsplit(r.url).netloc for r in requests} == {urlsplit(BASE_URL).netloc}
    before = len(requests)
    save(page, note="private words")
    expect(entries(page)).to_have_count(1)
    page.wait_for_timeout(300)
    assert len(requests) == before
    assert page.evaluate("fetch('https://example.com/').then(() => 'sent', () => 'blocked')") == "blocked"


def test_c9_nothing_is_cut_off_on_a_phone(shelf):
    shelf.set_viewport_size({"width": 360, "height": 740})
    save(shelf, "https://example.com/" + "long" * 60, "Averylongtopicname" * 5, "Unbrokenword" * 30)
    expect(entries(shelf)).to_have_count(1)
    assert shelf.evaluate("document.documentElement.scrollWidth <= innerWidth")


def test_c9_everything_works_with_only_the_keyboard_on_a_phone(shelf):
    shelf.set_viewport_size({"width": 360, "height": 740})
    save(shelf, "https://example.com/other", "Cooking", "Salt early")
    shelf.reload()

    def tab_to(target):
        for _ in range(20):
            if target.evaluate("e => e === document.activeElement"):
                return
            shelf.keyboard.press("Tab")
        raise AssertionError("Could not reach it with the Tab key")

    for label, text in [("Link", "https://example.com/one"), ("Topic", "Data AI"), ("What you learned", "By keyboard")]:
        tab_to(shelf.get_by_label(label, exact=True))
        shelf.keyboard.type(text)
    tab_to(shelf.get_by_role("button", name="Save"))
    shelf.keyboard.press("Enter")
    expect(entries(shelf).first).to_contain_text("By keyboard")
    tab_to(entries(shelf).first.get_by_role("link"))
    cooking = topics(shelf).filter(has_text="Cooking")
    tab_to(cooking)
    shelf.keyboard.press("Enter")
    expect(entries(shelf).first).to_contain_text("Salt early")
    expect(cooking).to_be_focused()


def test_r6_choosing_a_topic_on_a_phone_brings_it_into_view(shelf):
    shelf.set_viewport_size({"width": 360, "height": 740})
    save(shelf, topic="Cooking")
    save(shelf, topic="Data AI")
    topics(shelf).filter(has_text="Cooking").click()
    expect(shelf.get_by_role("heading", name="Cooking")).to_be_in_viewport()


def test_double_clicking_save_still_says_it_was_saved(shelf):
    shelf.get_by_label("Link", exact=True).fill("https://example.com/one")
    shelf.get_by_label("Topic", exact=True).fill("Data AI")
    shelf.get_by_label("What you learned").fill("Once")
    shelf.get_by_role("button", name="Save").dblclick()
    expect(shelf.get_by_text("Saved to Data AI")).to_be_visible()
    expect(shelf.get_by_text("Add a link.")).to_be_hidden()
    expect(entries(shelf)).to_have_count(1)


def test_saving_works_in_an_older_browser(context):
    context.add_init_script("delete URL.canParse")
    page = open_shelf(context)
    save(page)
    expect(entries(page)).to_have_count(1)


@pytest.mark.parametrize("field, value, message", [
    ("link", "", "Add a link"),
    ("link", "example.com", "http:// or https://"),
    ("link", "javascript:alert(1)", "http:// or https://"),
    ("link", "https://", "http:// or https://"),
    ("topic", "   ", "Add a topic"),
    ("note", "  ", "Add a note"),
    ("note", "x" * 2001, "2,000 characters"),
])
def test_c10_a_mistake_is_explained_beside_the_box_and_nothing_is_lost(shelf, field, value, message):
    typed = {"link": "https://example.com/one", "topic": "Data AI", "note": "What I learned", field: value}
    labels = {"link": "Link", "topic": "Topic", "note": "What you learned"}
    save(shelf, **typed)
    box = shelf.get_by_label(labels[field], exact=True)
    expect(box).to_have_accessible_description(re.compile(re.escape(message)))
    expect(box).to_be_focused()
    for name, label in labels.items():
        expect(shelf.get_by_label(label, exact=True)).to_have_value(typed[name])
    expect(entries(shelf)).to_have_count(0)


def test_c10_a_corrected_mistake_can_be_saved(shelf):
    save(shelf, link="example.com")
    save(shelf)
    expect(entries(shelf)).to_have_count(1)
    expect(shelf.get_by_text("http:// or https://")).to_be_hidden()


def test_a_long_note_shows_its_count_near_the_limit(shelf):
    note = shelf.get_by_label("What you learned")
    note.fill("x" * 1000)
    expect(shelf.get_by_text("of 2,000")).to_be_hidden()
    note.fill("x" * 1900)
    expect(shelf.get_by_text("1,900 of 2,000")).to_be_visible()


def test_c11_a_link_already_in_the_topic_is_not_saved_twice(shelf):
    save(shelf, note="First note")
    save(shelf, "https://example.com/two", "Other")
    save(shelf, " https://example.com/one ", "data ai", "Second note")
    expect(shelf.get_by_text("already in Data AI")).to_be_visible()
    expect(entries(shelf)).to_have_count(1)
    expect(entries(shelf).first).to_contain_text("First note")
    expect(shelf.get_by_label("What you learned")).to_have_value("Second note")


def test_c11_the_entry_already_saved_is_brought_into_view(shelf):
    for n in range(12):
        save(shelf, f"https://example.com/{n}", note=f"Note {n}")
    save(shelf, "https://example.com/0", note="Again")
    match = entries(shelf).filter(has_text="Already saved")
    expect(match).to_contain_text("Note 0")
    expect(match).to_be_in_viewport()


def test_r4_the_same_link_can_be_in_two_topics(shelf):
    save(shelf, topic="One")
    save(shelf, topic="Two")
    expect(topics(shelf)).to_have_count(2)


def test_c12_a_failed_save_says_so_and_keeps_what_was_typed(shelf):
    shelf.evaluate(BLOCK_SAVING)
    save(shelf)
    expect(shelf.get_by_text("not saved")).to_be_visible()
    expect(shelf.get_by_label("What you learned")).to_have_value("What I learned")
    expect(entries(shelf)).to_have_count(0)


def test_c12_blocked_storage_does_not_break_the_page(context):
    context.add_init_script("Object.defineProperty(window, 'localStorage', { get() { throw new DOMException('no', 'SecurityError') } })")
    page = open_shelf(context)
    save(page)
    expect(page.get_by_text("not saved")).to_be_visible()
    expect(page.get_by_label("What you learned")).to_have_value("What I learned")


def test_c12_saved_data_that_cannot_be_read_is_never_overwritten(shelf, context):
    shelf.evaluate("localStorage.setItem('topic-shelf', '{broken')")
    page = open_shelf(context)
    expect(page.get_by_text("could not be read")).to_be_visible()
    expect(page.get_by_text("Save your first link")).to_be_hidden()
    save(page)
    expect(page.get_by_text("not saved")).to_be_visible()
    assert page.evaluate("localStorage.getItem('topic-shelf')") == "{broken"


def test_c13_two_tabs_do_not_lose_each_others_entries(shelf, context):
    other = open_shelf(context)
    save(shelf, "https://example.com/one", note="From the first tab")
    save(other, "https://example.com/two", note="From the second tab")
    expect(entries(other)).to_have_count(2)
    topics(shelf).first.click()
    expect(entries(shelf)).to_have_count(2)


def test_c14_spaces_and_lines_show_exactly_as_typed(shelf):
    note = "    if x:\n        y()\n\nDone"
    save(shelf, note=note)
    assert entries(shelf).first.locator("p").text_content() == note


def test_c14_code_in_a_note_is_shown_and_never_run(shelf):
    code = "<img src=x onerror=\"document.title='run'\"> & <b>bold</b>"
    save(shelf, topic="<i>Code</i>", note=code)
    expect(entries(shelf).first).to_contain_text(code)
    expect(topics(shelf).first).to_contain_text("<i>Code</i>")
    assert shelf.title() != "run"
