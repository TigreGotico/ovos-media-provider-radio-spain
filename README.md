# ovos-media-provider-radio-spain

OVOS **MediaProvider** plugin for Spanish internet radio. Replaces the
deprecated OCP search skill
[`skill-ovos-radio-spain`](https://github.com/TigreGotico/skill-ovos-radio-spain).

The OCP pipeline loads MediaProvider plugins in-process instead of
broadcasting `ovos.common_play.query` over the bus and waiting for skills to
answer. It gates each plugin by routing rules and calls `search()` directly.
This plugin ships a curated, static catalog of Spanish radio stations
(`res/radios_es.json`). It exposes each matching station as a
[`mediavocab.Release`](https://github.com/TigreGotico/mediavocab) with
`MediaType.RADIO` and `StreamMode.CONTINUOUS`.

The catalog is a fixed list, so `search()` runs as a local fuzzy filter. It
scores each station name against `signals.title` with a Damerau-Levenshtein
similarity. Stations above a confidence threshold come back, best match
first.

## Install

```bash
pip install ovos-media-provider-radio-spain
```

## Routing

| Axis | Value |
|------|-------|
| `media` | `RADIO` |
| `playback_type` | `AUDIO` |
| `genre_filter` | *(none)* |

## Entry point

```toml
[project.entry-points."opm.media.provider"]
radio_spain = "ovos_media_provider_radio_spain:RadioSpainMediaProvider"
```

## Configuration

| Key | Default | Description |
|-----|---------|-------------|
| `min_confidence` | `60` | Minimum fuzzy-match confidence (0-100) for a station to be returned. |
| `max_results` | `10` | Maximum number of matching stations returned per search. |

## License

Apache-2.0
</content>
</invoke>
