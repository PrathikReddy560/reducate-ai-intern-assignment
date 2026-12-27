# Reducate.ai intern assignment · partial prototype

**Working now** — offline passage search, paired retrieval evaluation, university scoring and a silent [three-minute walkthrough](demo.mp4). **Pending** — Windows verification, local language model execution, answer grading, model demo and applicant interview. Search alone does not meet the language-model requirement. No inference service was used. Codex wrote this draft and code. The applicant must review and understand it before using it.

## Quick start on Windows x64

Open PowerShell in this directory. Python 3.12 alone is sufficient for these commands. Substitute python for py -3.12 if the launcher is missing and python --version reports 3.12.

```powershell
py -3.12 --version
py -3.12 qa.py "What is risk tolerance?"
py -3.12 check.py
py -3.12 score.py
```

Expect SEARCH ONLY and PDF page 12 first. To repeat the two experiments, run the following. These overwrite the search CSVs, including machine-specific timings. Preserve originals if needed. The quick path targets under ten minutes. Only Linux Python 3.12 was tested.

```powershell
py -3.12 evaluate.py 1
py -3.12 evaluate.py 3
```

[Questions and reference answers](data/questions.csv) · [One passage](search1.csv) · [Three passages](search3.csv) · [Scoring sheet](scores.csv) · [Methods and results](REPORT.md) · [Tools note](NOTE.md) · [Pitch](PITCH.md)

## Local language model path · planned, untested

No downloads have been authorized or performed for this setup. After approval, obtain only these files from the official sources. Check x64 with `[Environment]::Is64BitOperatingSystem` and `$env:PROCESSOR_ARCHITECTURE` (expect True and AMD64). No Ollama, pip, GPU or compiler is intended.

* [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct) has 0.49B parameters and an Apache 2.0 license. Choose [qwen2.5-0.5b-instruct-q4_k_m.gguf](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/tree/main), 491,400,032 bytes. Quantization reduces storage and can reduce accuracy.
* [llama.cpp b6000](https://github.com/ggml-org/llama.cpp/releases/tag/b6000) CPU archive llama-b6000-bin-win-cpu-x64.zip is 14,374,025 bytes. This pinned build is for reproducibility. Review applicable security updates before use. Keep the server on loopback only and use trusted local input.

Place both files in the repo root. The following commands verify the files before extraction. Run only after approval. If a runtime DLL is missing, stop and check dependencies before installing anything.

```powershell
$zip = 'llama-b6000-bin-win-cpu-x64.zip'
$m = 'qwen2.5-0.5b-instruct-q4_k_m.gguf'
if ((Get-FileHash $zip).Hash -ne 'b32ae2698268562f951c983cac8333607b9d5b546de17fd800a02fbc58b06b6d') { throw 'Runtime mismatch' }
if ((Get-FileHash $m).Hash -ne '74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db') { throw 'Model mismatch' }
Expand-Archive $zip -DestinationPath runtime
$exe = (Get-ChildItem runtime -Recurse -Filter llama-server.exe | Select-Object -First 1).FullName
& $exe -m $m --alias qwen --host 127.0.0.1 --port 8080 -c 4096 -ngl 0 -t 4
```

In a second PowerShell window in the same directory, wait for health status ok. Verify the listener belongs to the server just started. The Python client uses direct HTTP only to 127.0.0.1. There is no fallback.

```powershell
Invoke-RestMethod http://127.0.0.1:8080/health
$serverId = (Get-NetTCPConnection -LocalAddress 127.0.0.1 -LocalPort 8080 -State Listen).OwningProcess
Get-Process -Id $serverId | Select-Object Id,Path
py -3.12 qa.py --generate "What is risk tolerance?"
py -3.12 qa.py --generate "How many organizations downloaded the Playbook in June 2025?"
py -3.12 evaluate.py 1 --server-pid $serverId
py -3.12 evaluate.py 3 --server-pid $serverId
```

Check for a supported definition citing p.12 and ABSTAIN on the second prompt. These are expectations only. Stop the server with Ctrl+C. Grade generation1.csv and generation3.csv according to REPORT.md before running `py -3.12 grade.py`. Rerunning evaluation overwrites manual grades. Full runtime depends on laptop hardware and is unmeasured.
