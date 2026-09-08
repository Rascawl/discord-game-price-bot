import pandas as pd


class FindGame:
    def __init__(self, name):
        self.name = name
    def retrieve_data(self, file_path):
        
        df = pd.read_csv(file_path, index_col ="Name")
        

        return df.loc[self.name, 'AppID'].iloc[0]
