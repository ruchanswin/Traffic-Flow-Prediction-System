# Intro_To_AI_Assignment2B_2
## The results are already shown in each folder, so you don't need to run any commands for this repo, if you wanna try, here are the commands used in this project:
### 1. python3 train.py --model ***model_name***
### 2. python3 main.py --model ***model_name***
## model_name can be lstm, gru and xgboost
#### We finished each model one by one, so this code need to be run for each model after run train.py file.


### 3. python3 compare_models.py
it is used to create the comparison image in /image

this is the directory of our assignment:
├───Assignment 2B (contains documentation in Canvas)
├───cache
├───data
│   ├───Data_2006
│   │   ├───final_data (contains our processed data of SCATS Data October 2006, a file to split data and 3 model datasets)
│   │   └───scats_data (contains raw datasets)
│   └───Data_2024
│       ├───final_data_research (contains our processed data of SCATS Data 2024, a file to split data and 3 model datasets)
│       └───traffic_data (contains raw datasets of SCATS Data 2024, this folder has 12 sub-folders for 12 months)
│           ├───1
│           ├───10
│           ├───11
│           ├───12
│           ├───2
│           ├───3
│           ├───4
│           ├───5
│           ├───6
│           ├───7
│           ├───8
│           └───9
├───image (this one contains model comparison result)
├───model (this one contains model prediction results, evalution and saved models, trained on 2006 data)
│   ├───gru
│   ├───lstm
│   └───xgboost
├───model_2 (same with the model folder but this one trained on 2024 data)
│   ├───gru
│   ├───lstm
│   └───xgboost
├───scats_graph_exports (contains calculated edge costs for random 10 days in October 2006)
├───static (contains traffic path prediction results)
│   └───images
├───Test_Cases (contains 10 scenarios to be input for the UI)
advanced_data_processing.py (data processing for SCATS Data 2024)
compare_models.py (Model comparison file)
data_processing.py (data processing for SCATS Data October 2006)
edges.py (Model evaluation and path finding like the first assignment)
generate_node_map.py (plot the path visualization)
graph.txt (an example of how the test files in scats_graph_exports folder look like)
main.py (Entry point for both ML and A2A search execution)
search.py (search algorithms in assignment 2A with improvements based on tutor's feedback)
train_2.py (model training on SCATS Data 2024)
train.py (model training on SCATS Data 2006)
UI.py (display path visualization via a website)
