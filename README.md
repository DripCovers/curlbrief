# curlbrief

A Linux terminal filter that turns one curl response into a short, labeled report.
Python 3.9+ and the standard library. No API keys or network calls by the filter.

## Response overview in 1.1

    curl -sSi https://example.com | curlbrief

Use -i so the filter receives the status and content type. A body alone cannot
establish HTTP success or failure. Standard reason phrases are added to status
codes for readability. Redirects can produce several HTTP lines.

JSON summaries include object keys or array length. HTML summaries count headings,
anchors, images, forms and script tags in the first 131,072 decoded characters.
They also show up to five H2/H3 headings. This describes the returned markup only.
Scripts are never run. A script element does not establish the server language.

## Quick start

From the extracted directory, run the offline example.

    chmod +x curlbrief
    curl -sS "file://$PWD/examples/domain.json" | ./curlbrief

Install for your user, then use the command from any directory.

    install -Dm755 curlbrief "$HOME/.local/bin/curlbrief"
    export PATH="$HOME/.local/bin:$PATH"

If the command disappears in a new terminal, add the export line to your shell startup file.
Remove the installed copy with rm "$HOME/.local/bin/curlbrief".

## Usage

Append | curlbrief to a curl command that writes a response to standard output.
Replace an existing jq pretty-printer. Keep curl errors on stderr.
Use -i to include HTTP status and selected headers, or -I for headers alone.

    curl -sS -i https://example.com | curlbrief
    curlbrief -n 6 < examples/domain.json
    curlbrief --no-color < examples/domain.json

For Bash or Zsh scripts, set -o pipefail so curl failures propagate.
To preserve a local copy, pipe through tee response.json before curlbrief.
Treat saved responses and reports as potentially sensitive.

## What you get

- Domain RDAP reports prefer registrar, status, dates, nameservers and DNSSEC when supplied.
- JSON reports prioritize errors, names, IDs and common data fields. Lists show their length and up to three examples. Nested expansion stops at depth four.
- HTML reports show the title, first heading and description when found in the first 131,072 characters.
- Text gets a short preview. Binary or non-UTF-8 data gets a byte count.
- Common sensitive JSON keys are masked. Other data, including text and URLs, may still contain secrets.

The filter sees stdout only. It cannot read curl arguments or recover a body saved
with -o or -O. Use one finite response up to 8 MiB. Streaming, compressed bytes,
multiple combined bodies and arbitrary schemas cannot always be summarized.
Use curl --compressed for automatic HTTP decompression. The default is 15 rows
with values clipped to 300 characters. Summaries are selective, not full records.

Exit status 0 means a report was produced, even for HTTP errors. Empty stdin
returns 1. Oversized input or invalid options return 2.

## Test

    python3 -m unittest -v

The domain fixture is fictional. No live domain service is needed.
