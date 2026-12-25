"""Unit tests for RadioSpainMediaProvider.

The station catalog is a static bundled JSON list, so there is no network to
mock; tests run against the real package data and against an injected fake
catalog for deterministic scoring assertions.
"""
from mediavocab import MediaType, Release, Signals, StreamMode

from ovos_media_provider_radio_spain import (RadioSpainMediaProvider,
                                             load_stations)


def test_instantiation():
    prov = RadioSpainMediaProvider()
    assert prov.name == "radio_spain"


def test_bundled_catalog_loads():
    stations = load_stations()
    assert len(stations) > 100
    assert all(s.get("stream") for s in stations)
    assert all("name" in s for s in stations)


def test_search_accepts_context_kwargs():
    """The provider accepts the pipeline's request-context kwargs."""
    prov = RadioSpainMediaProvider()
    results = prov.search(
        Signals(medium=MediaType.RADIO, title="cadena cope"),
        lang="es-es",
        supported_playback_types={"audio"},
        blocked_genres={"adult"},
        region="ES",
        session_id="sess-1",
    )
    assert isinstance(results, list)
    assert all(isinstance(r, Release) for r in results)


def test_search_finds_known_station():
    prov = RadioSpainMediaProvider()
    results = prov.search(Signals(medium=MediaType.RADIO, title="Cadena COPE"))
    assert results
    top = results[0]
    assert isinstance(top, Release)
    assert top.work.media_type == MediaType.RADIO
    assert top.work.broadcaster_country == "ES"
    assert top.stream_mode == StreamMode.CONTINUOUS
    assert top.uri
    assert "cope" in top.work.title.lower()


def test_results_sorted_by_confidence():
    prov = RadioSpainMediaProvider()
    results = prov.search(Signals(medium=MediaType.RADIO, title="radio"))
    confidences = [r.match_confidence for r in results]
    assert confidences == sorted(confidences, reverse=True)


def test_search_no_query_browses_catalog():
    prov = RadioSpainMediaProvider({"max_results": 5})
    results = prov.search(Signals(medium=MediaType.RADIO))
    assert len(results) == 5
    assert all(isinstance(r, Release) for r in results)


def test_search_respects_max_results():
    prov = RadioSpainMediaProvider({"max_results": 3, "min_confidence": 0})
    results = prov.search(Signals(medium=MediaType.RADIO, title="radio"))
    assert len(results) <= 3


def test_search_no_match_returns_empty():
    prov = RadioSpainMediaProvider({"min_confidence": 95})
    results = prov.search(
        Signals(medium=MediaType.RADIO, title="zzzzz no such station qqqq"))
    assert results == []


def test_search_swallows_errors():
    prov = RadioSpainMediaProvider()
    prov.stations = [{"name": "Bad", "stream": "x", "image": "y"}]
    # force fuzzy_match path to blow up via a non-string name
    prov.stations = [{"stream": "x"}]  # missing "name" -> KeyError caught
    assert prov.search(Signals(medium=MediaType.RADIO, title="x")) == []


def test_the_work_has_the_country_of_the_broadcaster():
    from mediavocab import Work
    from mediavocab.text.compare import work_hash

    work = RadioSpainMediaProvider._station_to_release(load_stations()[0], 1.0).work
    slots = {"production_country", "publication_country", "broadcaster_country"}
    expected = Work(**work.model_dump(exclude=slots), broadcaster_country="ES")

    assert work == expected
    assert work.model_dump() == expected.model_dump()
    assert work_hash(work) == work_hash(expected)
