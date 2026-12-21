# build every figure, table and count into figures/_outputs/
default:
    cd figures/charting && just build
    cd figures/prisma && just
    cd figures/energy && just
    cd figures/workflows && just

# check the field types against Table.csv and the codebook
test:
    cd figures/charting && just test

clean:
    rm -rf figures/_outputs dist

# zip the tag at HEAD into dist/ for upload to Zenodo
zip:
    #!/usr/bin/env bash
    set -euo pipefail
    [ -z "$(git status --porcelain)" ] || { echo "error: working tree is not clean" >&2; exit 1; }
    tag=$(git describe --tags --exact-match HEAD)
    mkdir -p dist
    git archive --format=zip --prefix="lsm-surrogates-review-$tag/" \
        -o "dist/lsm-surrogates-review-$tag.zip" "$tag"
    echo "dist/lsm-surrogates-review-$tag.zip"

# publish a GitHub release for the tag at HEAD, with the zip attached
release: zip
    #!/usr/bin/env bash
    set -euo pipefail
    tag=$(git describe --tags --exact-match HEAD)
    [ "$(git ls-remote origin "refs/tags/$tag" | cut -f1)" = "$(git rev-parse "$tag")" ] \
        || { echo "error: $tag on origin differs from local, or is not pushed" >&2; exit 1; }
    gh release create "$tag" "dist/lsm-surrogates-review-$tag.zip" \
        --verify-tag --title "$tag" --notes-from-tag
