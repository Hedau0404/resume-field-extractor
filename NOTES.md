My design for resume field extractor is simple that it will involve two scripts ie.:
1. resume.pdf to extractor.py to labels.json
2. from labels.json to evaluate.py to finish off with evaluation 

I wanted to keep my design as simple as possible. (First decision)

Inside extractor.py, i use one function per field and one to combine them
like name, email, skills, experience, and text.

First I took 20 resumes from Internet(X and canva) and run the extractor
using command

```powershell
Get-ChildItem "data\resumes\*.pdf" | ForEach-Object {
    Write-Host "`nProcessing:" $_.Name
    python extractor.py $_.FullName
}
```

 and create the labels.json manually (second decision)

I rejected auto labels.json because its timeconsuming and low accuracy rate.

Weakness of this system - 
1. It cant handle image based resumes and one with bad orientation 
2. Experience Issues because it takes years from work, education and certification
3. Skills which i feed are shown (can be good and bad)

Result - 
Evaluated 20 resumes from data/resumes/

Baseline: normal extraction
Field               Correct   Total   Accuracy
------------------------------------------------
name                 17       20        85.0%
email                20       20       100.0%
experience_years      2       20        10.0%
skills               10       20        50.0%
All fields           49       80        61.3%

Experiment: lowercase all resume text first
Field               Correct   Total   Accuracy
------------------------------------------------
name                 17       20        85.0%
email                20       20       100.0%
experience_years      2       20        10.0%
skills               10       20        50.0%
All fields           49       80        61.3%

Experiment conclusion: compare the two tables. The code uses case-insensitive rules already,
so lowercasing the input is expected to leave the scores unchanged.

Five worst failures (showing up to 5; most incorrect fields first)

1. resume_16.pdf — 3 field(s) incorrect
   name: expected='Olivia Sanchez'; predicted='company policies.'
   Possible reason: The name rule only accepts a person-like line near the top of the file.
   experience_years: expected=5.5; predicted=7.2
   Possible reason: The date rule may miss an unsupported date format or count education dates as work experience.
   skills: expected=[]; predicted=['Communication']
   Possible reason: Only skills in the SKILLS list in extractor.py are returned.

2. resume_02.pdf — 2 field(s) incorrect
   experience_years: expected=1.0; predicted=5.5
   Possible reason: The date rule may miss an unsupported date format or count education dates as work experience.
   skills: expected=['Agile', 'Docker', 'FastAPI', 'Git', 'Java', 'JavaScript', 'Python', 'Scrum', 'SQL']; predicted=['Agile', 'Data Analysis', 'Docker', 'FastAPI', 'Git', 'Java', 'JavaScript', 'Machine Learning', 'Python', 'Scrum', 'SQL']
   Possible reason: Only skills in the SKILLS list in extractor.py are returned.

3. resume_03.pdf — 2 field(s) incorrect
   experience_years: expected=0.3; predicted=3.9
   Possible reason: The date rule may miss an unsupported date format or count education dates as work experience.
   skills: expected=['Agile', 'AWS', 'Django', 'Docker', 'FastAPI', 'Flask', 'Git', 'JavaScript', 'NumPy', 'Pandas', 'Python', 'React', 'SQL', 'TensorFlow', 'TypeScript']; predicted=['Agile', 'AWS', 'Deep Learning', 'Django', 'Docker', 'FastAPI', 'Flask', 'Git', 'JavaScript', 'NumPy', 'Pandas', 'Python', 'React', 'SQL', 'TensorFlow', 'TypeScript']
   Possible reason: Only skills in the SKILLS list in extractor.py are returned.

4. resume_05.pdf — 2 field(s) incorrect
   experience_years: expected=0.6; predicted=4.0
   Possible reason: The date rule may miss an unsupported date format or count education dates as work experience.
   skills: expected=['AWS', 'C', 'C++', 'FastAPI', 'Git', 'JavaScript', 'Node.js', 'Python', 'React', 'SQL']; predicted=['AWS', 'C', 'C++', 'FastAPI', 'Git', 'JavaScript', 'Leadership', 'Node.js', 'Python', 'React', 'Salesforce', 'SQL']
   Possible reason: Only skills in the SKILLS list in extractor.py are returned.

5. resume_07.pdf — 2 field(s) incorrect
   experience_years: expected=0.75; predicted=5.0
   Possible reason: The date rule may miss an unsupported date format or count education dates as work experience.
   skills: expected=['AWS', 'C', 'C++', 'CSS', 'Docker', 'FastAPI', 'Git', 'JavaScript', 'Kubernetes', 'Linux', 'Node.js', 'Python', 'PyTorch', 'React', 'SQL', 'TypeScript']; predicted=['AWS', 'C', 'C++', 'CSS', 'Docker', 'FastAPI', 'Git', 'JavaScript', 'Kubernetes', 'Leadership', 'Linux', 'Node.js', 'Python', 'PyTorch', 'React', 'SQL', 'TypeScript']
   Possible reason: Only skills in the SKILLS list in extractor.py are returned.





