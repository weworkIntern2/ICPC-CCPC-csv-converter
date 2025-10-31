import pandas as pd
import json
import re
from typing import Dict
import streamlit as st 

def extract_testcases(row: pd.Series) -> Dict[str, str]:
    """
    Extract testcases from a pandas Series (row) based on column patterns,
    but only include pairs where both input and output exist.
    """
    testcases = {}

    # Patterns
    sample_input_pattern = re.compile(r'sample_test_cases_input_(\d+)')
    sample_output_pattern = re.compile(r'sample_test_cases_output_(\d+)')
    sourced_input_pattern = re.compile(r'sourced_testcase_input_(\d+)')
    sourced_output_pattern = re.compile(r'sourced_testcase_output_(\d+)')

    # Temporary storage
    inputs = {}
    outputs = {}

    for col_name, value in row.items():
        if pd.isna(value) or value == '':
            continue

        if (m := sample_input_pattern.match(col_name)):
            inputs[f"sample_test_cases_input_{m.group(1)}"] = str(value)
        elif (m := sample_output_pattern.match(col_name)):
            outputs[f"sample_test_cases_output_{m.group(1)}"] = str(value)
        elif (m := sourced_input_pattern.match(col_name)):
            inputs[f"sourced_testcase_input_{m.group(1)}"] = str(value)
        elif (m := sourced_output_pattern.match(col_name)):
            outputs[f"sourced_testcase_output_{m.group(1)}"] = str(value)

    # Keep only pairs where both input and output exist
    for key in inputs:
        output_key = key.replace("input", "output")
        if output_key in outputs:
            testcases[key] = inputs[key]
            testcases[output_key] = outputs[output_key]

    return testcases

def main(): 
    uploaded_file = st.file_uploader("Upload a CSV file", type=["csv"])
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        st.write(df)

        # Convert to JSONL format (one JSON object per line)
        if st.button("Convert to JSONL"):
            jsonl_content = ""
            unique_urls = df['url'].unique()
            for url in unique_urls:
                solutions = []
                prompt = None
                prompt_id = None
                competition_name = None
                year = None
                testcases = None

                for __, row in df.iterrows():
                    if row['url'] == url:
                        if prompt is None:
                            prompt = row['prompt']
                        if year is None:
                            year = row['year']
                        if competition_name is None:
                            competition_name = row['competition name']
                        if prompt_id is None:
                            prompt_id = row['prompt_id']
                        if testcases is None:
                            testcases = extract_testcases(row)
                        json_obj = {
                            "id": str(row['id']),
                            "language": str(row['language']),
                            "code": str(row['solutions']),
                            "solution url": str(row['Solution URL']),
                            "is_positive": bool(row['is_positive'])
                        }
                        solutions.append(json_obj)
                
                json_obj = {
                    "prompt_id": str(prompt_id),
                    "url": str(url),
                    "prompt": str(prompt),
                    "competition_name": str(competition_name),
                    "year": str(year),
                    "solutions": solutions
                }
                
                # Add testcases as individual key-value pairs
                json_obj.update(testcases)

                jsonl_content += json.dumps(json_obj, ensure_ascii=False) + '\n'
            
            # Provide download button
            st.download_button(
                label="Download JSONL",
                data=jsonl_content,
                file_name="converted.jsonl",
                mime="application/jsonl"
            )
            
            # Show preview
            st.text_area("Preview (first 2000 chars)", jsonl_content[:2000], height=200)

if __name__ == "__main__":
    main()
