# Portable reading edition

Open [index.html](index.html) from the extracted folder. The single file contains the resource, editable worksheet layouts, examples, source notes, rights notices and complete master prompt. Open it in a browser. Choose **Master AI prompt** and **Copy prompt**. If clipboard access is unavailable, the button selects the full text for manual copying.

To build the same edition locally using Python 3 and Python Markdown 3.7, run this command from the repository root.

```sh
python editions/build_reader.py > Prepare_Data_Room_Reading_Edition.html
```

The reader opens offline with embedded Space Grotesk and DM Sans. External source links open only when a reader follows them. Every internal chapter link stays in the document. The canonical [methodology](../methodology.md), [worksheets](../templates/review-cycle.md) and [master prompt](../prompts/master.md) are editable Markdown. Font notices are included in the document and [rights inventory](../NOTICE.md).
