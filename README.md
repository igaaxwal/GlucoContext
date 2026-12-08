# GlucoContext

GlucoContext is my final year project for the BSc (Hons) in Computing at the National College of Ireland.

The project looks at glucose readings around recorded food events in the D1NAMO dataset.
It is an academic prototype. It is not designed to provide a diagnosis,
recommend insulin doses or give treatment advice.

## Current progress

- Completed the first Python exploration of the glucose, food and insulin files.
- Checked the available files for nine participants.
- Used participant 001 to test food-event grouping and glucose matching.
- Created a participant summary and an example timeline graph.

The Streamlit prototype allows me to select a participant and date.
I can view glucose and insulin charts, recorded entries and data quality checks.

The Food events tab groups entries that were recorded close together.
It currently uses a gap of 30 minutes, which was the value used during the first notebook exploration.
I can change this to 15 or 60 minutes to compare how the groups change. Clustering has not been added yet.

## Repository contents

- `notebooks/01_d1namo_exploration.ipynb`: notebook used for the first dataset exploration.
- `outputs/d1namo_participant_summary.csv`: results of the file checks for nine participants.
- `outputs/participant_001_2014-10-03.png`: example timeline showing glucose, food and insulin data.
- `app.py`: Streamlit data explorer.
- `src/data_loader.py`: checks files, reads timestamps and reports data-quality problems.
- `src/food_events.py`: groups dated food entries into candidate events.
- `tests/`: automated checks that use small generated examples.
- `requirements.txt`: package versions used by the prototype.
- `PROTOTYPE_SETUP.md`: installation, dataset layout and run instructions.

## Dataset

Source: [D1NAMO on Zenodo](https://zenodo.org/records/5651217)

DOI: 10.5281/zenodo.5651217

The raw dataset files are stored separately and are not included in this repository. 
At the moment, the notebook expects the extracted dataset to be in a sibling D1NAMO folder under Working Files. 
The prototype also accepts a dataset folder through its sidebar or the GLUCOCONTEXT_DATA_DIR environment variable. 
Installation steps, the expected dataset layout, run commands and automated checks are available in [Prototype setup](PROTOTYPE_SETUP.md)

## Limitations

D1NAMO is a small dataset and the recording periods are different across the files. 
Some participants are also missing food timestamps or have large gaps in their glucose readings. 
The rules for grouping food events and choosing analysis windows have not been finalised yet.

Food entries are grouped using the time since the previous entry.
An event may last longer than the selected gap if each new entry remains close to the one before it.
A group can cross midnight and appear on both dates.

Food entries without a date are left out of the groups but remain available in the data quality view.
Duplicate entries are kept.
The groups are candidate food events and should not be treated as confirmed meals.

Similar glucose patterns do not prove that food caused the changes.

## Next development

Next, I will review the candidate food events and check how many usable glucose response windows are available for each participant.
I will then test a simple clustering method.