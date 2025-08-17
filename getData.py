import requests
import json
import csv

# Parameters for API requests
params = {}

# Onshape API authentication credentials
access_key = "mnzG4XRT9mjvKRuyN61QPXbX"
secret_key = "nm4YlfbgsoewAWNPRqU8lHn6QF0JS2U557EXfzmGjEy48vxF"

# HTTP headers for API requests
headers = {
    'Accept': 'application/json;charset=UTF-8; qs=0.09',
    'Content-Type': 'application/json'
}

# Get user input for number of files (documents) to process
files = int(input("num: "))  # total number of documents to process
offset = input("int: ")      # offset to start fetching documents from
point = 0                    # current document index
error = 0                    # error counter

# Open a CSV file for writing extracted data
with open('dataTable.csv', 'w', newline='') as csvfile:
    writer = csv.writer(csvfile, delimiter=',', quotechar='|', quoting=csv.QUOTE_MINIMAL)

    while point < files:
        try:
            # Fetch list of documents from Onshape API with pagination
            response = requests.get(
                f"https://cad.onshape.com/api/v12/documents?filter=4&ownerType=2&sortColumn=name&sortOrder=desc&offset={offset}&limit={files}",
                params=params,
                auth=(access_key, secret_key),
                headers=headers
            )
            
            # Extract workspace ID and document ID from response
            wid = json.dumps(response.json()["items"][point]["defaultWorkspace"]["id"], indent=4)
            did = json.dumps(response.json()["items"][point]["id"], indent=4)

            # Construct partial document URL
            url = did[1:-1] + "/w/" + wid[1:-1]

            # Extract the document ID portion from the URL
            pos = 0
            while url[pos] != "/":
                pos += 1
            api_url = "https://cad.onshape.com/api/v12/documents/" + url[:pos]

            # Request document metadata
            response = requests.get(api_url, params=params, auth=(access_key, secret_key), headers=headers)
            Name = json.dumps(response.json()["name"], indent=4)
            Owner = json.dumps(response.json()["owner"]["name"], indent=4)

            # Construct full document history API URL
            api_url = "https://cad.onshape.com/api/v12/documents/d/" + url + "/documenthistory"

            # Request document history
            response = requests.get(api_url, params=params, auth=(access_key, secret_key), headers=headers)

            # Extract descriptions of document history actions
            actions = []
            for n in response.json():
                actions.append(n["description"])

            # Write document name, owner, and actions to CSV
            line = [Name, Owner]
            line.extend(actions)
            writer.writerow(line)

            print(point)
            point += 1

        except:
            # Skip and count errors (e.g., if document index is out of range or API fails)
            error += 1
            point += 1

# Print total number of errors encountered during execution
print(error)
