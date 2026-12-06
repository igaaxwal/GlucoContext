# GlucoContext

GlucoContext is my final year project for the BSc (Hons) in Computing at the National College of Ireland.

The project looks at glucose readings around recorded food events in the D1NAMO dataset.
It is an academic prototype. It is not designed to provide a diagnosis,
recommend insulin doses or give treatment advice.

## Current progress

- Ran an initial Python exploration of the glucose, food and insulin files.
- Checked the quality of the files for nine participants.
- Tested food event grouping and glucose matching using participant 001.
- Produced a participant summary and an example timeline graph.

The application prototype and clustering test still need to be developed.

## Repository contents

- `notebooks/01_d1namo_exploration.ipynb`: notebook used for the first dataset exploration.
- `outputs/d1namo_participant_summary.csv`: results of the file checks for nine participants.
- `outputs/participant_001_2014-10-03.png`: example timeline showing glucose, food and insulin data.

## Dataset

Source: [D1NAMO on Zenodo](https://zenodo.org/records/5651217)

DOI: 10.5281/zenodo.5651217

The raw dataset files are stored separately and are not included in this repository. 
At the moment, the notebook expects the extracted dataset to be in a sibling D1NAMO folder under Working Files. 
I will add portable setup instructions during prototype development.

## Limitations

D1NAMO is a small dataset and the recording periods are different across the files. 
Some participants are also missing food timestamps or have large gaps in their glucose readings. 
The rules for grouping food events and choosing analysis windows have not been finalised yet.

Similar glucose patterns do not prove that food caused the changes.

## Next development

Next, I will build the data explorer and check how many usable event windows are available across the participants. 
After that, I will test a simple clustering approach.