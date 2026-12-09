"""Public accessors for titles and identifiers."""

import pytest

from bluecore_client import title_of, uri_of


class TestTitleExtraction:
    """BIBFRAME nests the title, and compaction makes its shape inconsistent.

    In bluecore_api's own sample/batch-small.jsonld, one Work has `title` as a
    dict and the next has it as a list, so both have to work.
    """

    def test_a_title_given_as_a_dict(self):
        assert title_of({"title": {"mainTitle": "Le mal joli"}}) == "Le mal joli"

    def test_a_title_given_as_a_list(self):
        assert title_of({"title": [{"mainTitle": "Le mal joli"}]}) == "Le mal joli"

    def test_a_title_nested_under_data(self):
        item = {"data": {"title": {"mainTitle": "Le mal joli"}}}
        assert title_of(item) == "Le mal joli"

    def test_a_main_title_that_is_itself_a_list(self):
        assert title_of({"title": [{"mainTitle": ["First", "Second"]}]}) == "First"

    def test_a_main_title_wrapped_as_a_typed_literal(self):
        item = {"title": [{"mainTitle": {"@value": "Le mal joli"}}]}
        assert title_of(item) == "Le mal joli"

    def test_no_title_at_all(self):
        assert title_of({}) is None

    def test_a_title_that_is_already_a_string(self):
        assert title_of({"title": "Le mal joli"}) == "Le mal joli"

    def test_skips_an_empty_entry_to_find_a_real_title(self):
        """The sample data really does contain empty title objects."""
        assert title_of({"title": [{}, {"mainTitle": "Le mal joli"}]}) == "Le mal joli"

    def test_lists_at_each_level(self):
        item = {
            "data": [
                {},
                {"title": [{"mainTitle": [{"@value": ["First", "Second"]}]}]},
            ]
        }
        assert title_of(item) == "First"

    @pytest.mark.parametrize(
        "item",
        [
            {"title": ["Le mal joli"]},
            {"title": {"@value": "Le mal joli"}},
            {"mainTitle": [{"@value": "Le mal joli"}]},
            {"title": [], "mainTitle": "Le mal joli"},
        ],
    )
    def test_compacted_titles(self, item):
        assert title_of(item) == "Le mal joli"

    @pytest.mark.parametrize("title", ["", [""], {"mainTitle": {"@value": ""}}])
    def test_preserves_an_empty_title(self, title):
        assert title_of({"data": {"title": title}}) == ""

    @pytest.mark.parametrize("title", [None, [], {}, [{"mainTitle": []}]])
    def test_missing_title_in_a_wrapped_graph(self, title):
        assert title_of({"data": {"title": title}}) is None


class TestUriExtraction:
    @pytest.mark.parametrize(
        "item",
        [
            {"uri": "work:1", "@id": "graph:1", "uuid": "w1"},
            {"@id": "work:1"},
            {"uri": ["work:1", "work:2"]},
            {"data": {"@id": "work:1"}},
            {"data": [{}, {"@id": [None, "work:1", "work:2"]}]},
            {"data": [{"uri": [{"@id": ["work:1"]}]}]},
        ],
    )
    def test_reads_a_uri_from_a_result_or_graph(self, item):
        assert uri_of(item) == "work:1"

    def test_falls_back_to_uuid_before_checking_the_embedded_graph(self):
        item = {"uri": [""], "uuid": ["w1"], "data": {"@id": "work:1"}}
        assert uri_of(item) == "w1"

    @pytest.mark.parametrize("item", [{}, {"data": []}, {"data": {"@id": []}}])
    def test_missing_uri(self, item):
        assert uri_of(item) is None
