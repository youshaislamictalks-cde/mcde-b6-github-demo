# The Android App Market on Google Play

This project is designed to run in the Jupyter Notebook (`.ipynb`) file.
There is no `.py` file to run.

## Project structure

- `The_Android_App_Market.ipynb` — main project notebook containing the completed tasks.
- `datasets/apps.csv` — Google Play apps dataset.
- `datasets/user_reviews.csv` — user reviews dataset.
- `requirements.txt` — Python packages required by the notebook.

## Run in VS Code

1. Extract the ZIP file.
2. Open the extracted `Android_App_Market_Notebook_Project` folder in VS Code.
3. Install the **Python** and **Jupyter** extensions if VS Code asks.
4. Open `The_Android_App_Market.ipynb`.
5. If prompted, select a Python interpreter/kernel.
6. Open the VS Code terminal and install the required packages:

   ```bash
   python -m pip install -r requirements.txt
   ```

7. In the notebook, choose **Run All** to execute every task from top to bottom.

Important: Keep the `datasets` folder in the same project folder as the notebook.
Do not move the notebook away from the `datasets` folder.
