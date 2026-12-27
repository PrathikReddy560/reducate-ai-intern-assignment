# Evidence and limitations

## Passage search

[NIST AI 100-1, January 2023](https://doi.org/10.6028/NIST.AI.100-1) is a public framework with definitions, policy guidance and tables. [Original PDF](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf) is included unchanged. Physical PDF pages 1–48 include front matter. For example PDF 12 carries printed page 7. Poppler pdftotext with default settings split on form feeds produces data/pages.json after trimming the final whitespace. Tables may read out of order.

qa.py splits each page into 120-word passages with 45 words of overlap. It removes common question words, counts matches up to twice per term and weights rare terms more heavily using inverse passage frequency. Dividing by the square root of length plus 40 limits preference for long passages without strongly favoring short fragments. No answer key enters retrieval. Overlap permits repeated pages.

Two separate Python 3.12.14 Linux processes ran the same 25 ordered prompts. Only k changed. A hit means any returned passage has an accepted page number. This permissive measure misses incomplete quotations. Hard questions require distinctions, conditions or multiple parts, mostly on one page. The author used the same document to draft and check questions, so this is a small development set with substantial vocabulary overlap.

|Passages|Easy hits|Hard hits|Total hits|Unanswerable with matches|Mean ms|Median ms|Peak MiB|
|---|---|---|---|---|---|---|---|
|1|9/10|10/10|95%|5/5|3.21|3.124|13.62|
|3|10/10|10/10|100%|5/5|1.88|1.917|13.38|

Time covers search after indexing, before CSV writing. Memory is cumulative process peak RSS. Both settings sort the entire index. One short run per setting cannot establish a speed or memory advantage. Three passages recovered one page at the cost of more text for the future model.

### Worst observed retrieval failures

1. Q2 gets credit on page 14 even though the passage starts with “verification, and validation”. Neither run gives the full TEVV expansion. Align chunks with sentences.
2. Q10 ranks a measurement table on page 34 ahead of the definition on page 9. Increasing k recovers it twice.
3. Q24 retrieves real Playbook text on page 26 without the requested download count. Q22 finds a discussion of tolerance without a mandated number. All five negative controls get candidates. Search has no relevance threshold beyond positive overlap.

### Local evaluation still required

Model answer accuracy, hallucinations, response latency and model memory remain unknown. No zero values should be inferred. After the README run, compare each answer against the PDF and displayed passages. Enter correct=1 only for a complete accurate response with every material claim supported and correctly cited, or an explicit abstention without invented details on a negative control. Otherwise enter 0. Mark hallucination=1 for any unsupported factual assertion or invented citation, 0 otherwise. A missed answer or omitted citation alone can fail accuracy without hallucination. Record reasons in notes. Inspect refusals separately. Compare grade.py outputs and document the most consequential unsupported answers, regressions and missed answers by ID.

The timer will include search and loopback generation after startup. Windows memory fields track process lifetime peak working sets separately. The server persists across runs, so its second peak includes earlier work. For independent peaks restart the server and repeat identical warmups before each k, refreshing the PID. Do not add process peaks as concurrent memory.

## Which pilots merit further research?

I assumed a technology-focused document QA pilot. The sample is the entire Haryana table in [Wikipedia contributors, List of private universities in India, revision 1392806493](https://en.wikipedia.org/w/index.php?oldid=1392806493#Haryana). The [raw extract](data/haryana.csv) preserves source labels, dates and footnotes. Each source link points to the corresponding reference within that revision. Extracted and adapted table data are [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). This single secondary source can be stale. Institution names and recognition have not been independently verified. No national representativeness, quality or sales likelihood is implied.

* Subject fit awards 50 for technology, otherwise 30 for management, 20 for general or 10 for other fields. A technical department could help evaluate a local model. Broad labels can miss such departments.
* Maturity awards two points per year from establishment through the 2025 benchmark, capped at 30. Older institutions may have accumulated more policy documents. This assumption favors incumbents.
* Documentation awards 20 for a Yes inspection-report flag, a lead for public material. No earns zero and indicates no positive flag in this table. It says nothing about compliance. Alphabetical order breaks ties.

|Priority|Points|Reason and next check|
|---|---:|---|
|The NorthCap University|100|Technology and management, full age credit since 2009 and a report flag. Resolve note 10 first.|
|BML Munjal University|92|Same field and flag, 22 maturity points since 2014. Verify the committee record.|
|NIILM University, Kaithal|78|Technology and management plus 28 maturity points. Locate an accessible handbook before a pilot.|
|Manav Rachna University|72|Same fields and 2014 establishment as BML but no positive report flag. Check document availability.|
|Amity University, Gurgaon|70|General, established 2010 and report listed. Tied with Apeejay Stya and Maharishi Markandeshwar, Sadopur. Alphabetical order alone selects Amity.|

Note 10 flags a listed report despite a record saying no expert committee was constituted. Removing documentation points from both affected leaders reduces NorthCap to 80 and BML to 72. NIILM rises to second, and BML ties Manav Rachna. Verify primary records before any decision.
