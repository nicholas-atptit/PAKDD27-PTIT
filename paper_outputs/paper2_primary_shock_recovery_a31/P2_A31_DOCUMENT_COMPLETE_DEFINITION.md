# P2-A3.1 document-complete definition audit

The A3 value 16,124 is not a count of semantically complete documents. It is the count of disclosure rows whose `document_retrieval_complete` flag is true. Of those rows, 16,101 have one or more listed attachments and 23 have no attachment listed. Nineteen rows have incomplete retrieval, all with recorded HTTP 404 attachment errors.

| Layer | Definition | A3.1 observed status |
| --- | --- | --- |
| Metadata complete | Stable record/security/ticker/time/source/title/body metadata exists | 16,143 rows meet the minimum record contract; 19 lack a source category |
| Attachment downloaded | Every listed attachment for the disclosure was captured | 16,101 rows with positive attachment counts; 23 rows have no attachment listed |
| Attachment parseable | Each captured attachment was opened by a format-aware parser | NOT AUDITED by A3 |
| Text extracted | Parsed document text is stored with record-level lineage | 0 rows |
| Semantic input available | Title and decoded HOSE summary body can be constructed | 16,143 rows after the technical handoff repair |
| Full document evidentially usable | Parsed full text is linked and available to semantic review | 0 rows established |

A3.1 therefore does not use `document_complete = TRUE`. The precise A3 field is reported as `ATTACHMENT_DOWNLOAD_COMPLETE_TEXT_NOT_AUDITED`, or `NO_ATTACHMENT_LISTED_METADATA_COMPLETE_ONLY` when no attachment exists. This correction does not invalidate the captured bytes or their hashes; it prevents retrieval completion from being mistaken for parse, text, or semantic completion.
