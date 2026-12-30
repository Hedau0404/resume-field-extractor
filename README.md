My design for resume field extractor is simple that it will involve two scripts ie.:
1. resume.pdf to extractor.py to labels.json
2. from labels.json to evaluate.py to finish off with evaluation 

Inside extractor.py, i use one function per field and one to combine them
like name, email, skills, experience, and text

First I took 20 resumes from Internet(X and canva) and run the extractor
using command

```powershell
Get-ChildItem "data\resumes\*.pdf" | ForEach-Object {
    Write-Host "`nProcessing:" $_.Name
    python extractor.py $_.FullName
}
```

 and create the labels.json manually

