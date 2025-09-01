import json
from playwright.sync_api import sync_playwright
import pandas as pd

def get_ids():
    """This function loads in the project data scraped with the Get_NPOs_PostCodeLotterie.py script.
    It returns the list of project IDs for which the full project info should be fetched."""
    df = pd.read_csv("project_data_postcodelotterie.csv", delimiter = ";")

    id_list = df["id"].to_list()

    return id_list

def get_json_from_id(id_list):
    """This function constructs an URL from the Postcode Lotterie API and retrieves the JSON file
    containing the project information from the page."""

    # container for all extracted jsons
    all_data = []

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()

        for id in id_list:
            # construct url to json
            url = "https://www.postcode-lotterie.de/cms-assets/charity-map/" + id + ".json"

            page.goto(url)

            # locate the json file in the source code
            json_locator = page.locator('pre')
            json_locator.wait_for(state="attached")

            # extract text from the page
            json_text = json_locator.inner_text()

            # parse the string into a python dictionary
            try:
                data = json.loads(json_text)
                print(f"Successfully extracted and parsed JSON for project ID {id}.")
                all_data.append(data)
            except json.JSONDecodeError as e:
                print(f"Failed to parse JSON: {e}")
                print(f"Page content was not valid JSON for project ID {id}.")

        browser.close()
        return all_data

def json_list_to_csv(json_data):
    """This function transforms the list of JSON data into a CSV file."""
    df = pd.DataFrame(json_data)
    df.to_csv("full_project_data_postcodelotterie.csv", index = False)

if __name__ == "__main__":
    id_list = get_ids()
    all_data = get_json_from_id(id_list)
    json_list_to_csv(all_data)