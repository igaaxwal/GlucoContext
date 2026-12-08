# Running the GlucoContext data explorer

## Current features

The prototype loads the D1NAMO files and allows me to select a participant and date.
It shows the CGM readings with the recorded food times and insulin entries.
Manual glucose readings are available in the records tab.
The data quality tab checks the selected participant for missing timestamps,
duplicate rows and gaps between CGM readings. Records without a date are still available to review.

The Food events tab groups dated food entries based on the time since the previous entry.
I can choose a gap of 15, 30 or 60 minutes.
The default is 30 minutes because this was the value used during the provisional notebook exploration.

Food groups are created from the participant’s full file before the application selects events for the displayed date.
This means that an event remains together if it crosses midnight. Duplicate food entries are kept.
Entries without a date remain in the data quality view.

Glucose response windows and clustering have not been added yet. 
The units also need to be checked against the D1NAMO documentation,
so the application currently describes them as recorded values.



## Python environment

I tested the prototype using Python 3.12.6. The package versions are listed in requirements.txt.
On Windows, I store the Python environment at a short path. This avoids the long path installation error I encountered when the environment was inside the OneDrive folder.

Run the following commands in PowerShell from the GlucoContext project folder:

```powershell
python -m venv "$env:USERPROFILE\venvs\glucocontext"
& "$env:USERPROFILE\venvs\glucocontext\Scripts\python.exe" -m pip install -r requirements.txt
& "$env:USERPROFILE\venvs\glucocontext\Scripts\python.exe" -m pip check
```

If the environment is already installed, use the run command in the Start the application section.

## Dataset location

Download D1NAMO separately from https://zenodo.org/records/5651217 and follow its licence and attribution requirements.
The raw dataset files are not included in this repository.

My current folder layout uses the following default location:

```text
Working Files/
  GlucoContext/
    app.py
  D1NAMO/
    diabetes_subset_pictures-glucose-food-insulin/
      diabetes_subset_pictures-glucose-food-insulin/
        001/
          glucose.csv
          food.csv
          insulin.csv
        002/
        ...
```

A different folder can be used by entering the location that contains folders 001 to 009 in the Dataset folder field.
The same location can also be set through GLUCOCONTEXT_DATA_DIR before starting the application.
This does not require any changes to the source code.

## Start the application

```powershell
& "$env:USERPROFILE\venvs\glucocontext\Scripts\python.exe" -m streamlit run app.py
```

The application should open in the browser. If it does not, open the Local URL shown in the terminal.
The terminal must remain running while the application is being used. Press Ctrl+C to stop it.

## Run the automated checks

```powershell
& "$env:USERPROFILE\venvs\glucocontext\Scripts\python.exe" -m pytest -q
```

The automated checks use small generated fixtures instead of the D1NAMO records.
They check date parsing, missing timestamps, missing insulin values and day boundaries.
Missing files or columns, incorrect dataset locations and breaks between plotted CGM segments are also covered.

The food event checks cover the available gap settings,
entry order and chained entries.
They also check missing timestamps or descriptions, empty inputs, events that cross midnight and duplicate entries.

## Interpretation limits

A gap longer than six minutes causes the plotted CGM line to break.
This rule is currently used for the graph only and has not been accepted for selecting analysis windows.

The application does not interpolate missing glucose readings or replace missing insulin values with zero.
A missing record also cannot confirm that an event did not happen.

GlucoContext is an academic data explorer and does not provide diagnosis or treatment advice.
