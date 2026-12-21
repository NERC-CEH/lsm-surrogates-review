# Site

Requires [Quarto](https://quarto.org), [just](https://just.systems), [uv](https://docs.astral.sh/uv/) and `curl`.

```sh
just build    # render into _site/
just preview  # live preview
just clean    # remove everything fetched, copied or rendered
```

`build` and `preview` first fetch the UKCEH brand and the citation style, and copy the protocol and codebook in from the rest of the repository.
