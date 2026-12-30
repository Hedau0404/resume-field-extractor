# Resume Field Extractor

A Python-based project that extracts key information from PDF resumes and evaluates the accuracy of the extracted fields against manually prepared labels.


### 1. Clone the repository

```powershell

git clone https://github.com/Hedau0404/resume-field-extractor.git
cd resume-field-extractor

```
### 2. Dataset

I collected 20 PDF resumes from online sources, including X and Canva.

These resumes were used as the dataset for testing the extraction system.

Each resume was stored inside:

data/resumes/

The resumes were named consistently, for example:

resume_01.pdf
resume_02.pdf
resume_03.pdf
...
resume_20.pdf

The dataset was used to test how the extractor performs on different resume formats and layouts.
using

```powershell
$i = 1; Get-ChildItem -Filter "Resume (*.pdf" | Sort-Object Name | ForEach-Object { Rename-Item $_ -NewName ("resume_{0:D2}.pdf" -f $i); $i++ }
```

### 3. Create and Activate virtual env

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 4. Install requirements.txt
```powershell
pip install -r requirements.txt
```
### 5. Run Extractor
for single file 
```powershell
python extractor.py data/resumes/resume_01.pdf
```
for all files
```powershell
Get-ChildItem "data\resumes\*.pdf" | ForEach-Object {
>>     Write-Host "`nProcessing:" $_.Name
>>     python extractor.py $_.FullName
>> }
```

### 6. Run evaluate.py
