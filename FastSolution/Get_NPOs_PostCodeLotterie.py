import json
from playwright.sync_api import sync_playwright
import pandas as pd

def get_and_save_nested_data(url):
    """
    Navigates to a URL, extracts the full __NEXT_DATA__ JSON dictionary,
    navigates to the nested 'data' tab, and saves it to a file.
    """
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()

        try:
            page.goto(url)

            # locate the script with the ID __NEXT_DATA__ which contains the json with the project info
            script_locator = page.locator('script#__NEXT_DATA__[type="application/json"]')
            script_locator.wait_for(state="attached")

            # extract text from script
            json_text = script_locator.inner_text()
            full_data = json.loads(json_text)

            # navigate to the data-tab, which is nested inside the dictionary
            props = full_data.get("props", {})
            page_props = props.get("pageProps", {})
            story = page_props.get("story", {})
            content = story.get("content", {})
            body = content.get("body", [])

            # check if the 'body' list is not empty and get the first item
            if body and isinstance(body, list) and len(body) > 0:
                first_body_item = body[0]
                data_tab = first_body_item.get("data")
            else:
                data_tab = None

            # check if the nested "data" was found before saving
            if data_tab:
                print(f"Successfully found the nested 'data' tab.")
                return data_tab
            else:
                print("The nested 'data' tab was not found in the JSON.")


        except Exception as e:
            print(f"An error occurred: {e}")
            return False
        finally:
            browser.close()


def convert_json_to_csv(data, filename="project_data_postcodelotterie.csv"):
    """
    Takes a list of dictionaries (JSON data), converts it to a pandas DataFrame,
    and saves it to a CSV file.
    """
    if not data or not isinstance(data, list):
        print("Data is empty or not in the expected list format. CSV not created.")
        return False

    try:
        # create a df from the list of dictionaries
        df = pd.DataFrame(data)

        # save the df to a csv file
        df.to_csv(filename, index=False, sep=';', encoding='utf-8')

        print(f"Successfully converted data to CSV and saved to {filename}.")
        return True
    except Exception as e:
        print(f"An error occurred while writing to CSV: {e}")
        return False

if __name__ == "__main__":
    url = "https://www.postcode-lotterie.de/projektekarte"
    project_data = get_and_save_nested_data(url)
    if project_data:
        convert_json_to_csv(project_data)
