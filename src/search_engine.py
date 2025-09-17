import glob
import os

def start_search(file_string: str, containing_text: str, folder_path: str,
                 file_case: bool = False, text_case: bool = False, subfolders: bool = False) -> dict:
    """
    Start the search process with the provided parameters.
    """
    results = [] # A list of SearchResultItem objects to store search results.
    pathname = os.path.join('**', file_string) if subfolders else file_string
    for ifile in glob.iglob(pathname, root_dir=folder_path, recursive=subfolders):
        # get the full path of ifile
        full_ifile = os.path.join(folder_path, ifile)
        print(f"{full_ifile}")
        # Read each line of ifile
        with open(full_ifile, 'r', encoding='utf-8', errors='ignore') as fr:
            for line_num, line in enumerate(fr, 1):
                # Check if the line contains the specified text
                if check_if_text_in_line(line, containing_text, text_case):
                    # Print the file name and the line containing the text
                    print(f"Found '{containing_text}' in {full_ifile}: {line.strip()}")
                    # Record the ifile name, ifile directory, line number, and line content
                    if full_ifile not in results:
                        results.append(SearchResultItem(full_ifile))
                    # Add the hit to the SearchResultItem
                    hits = line.count(containing_text) if text_case else line.lower().count(containing_text.lower())
                    results[-1].add_hit(line_num, line.strip(), hits)
    return results

def check_if_text_in_line(line: str, text: str, case_sensitive: bool) -> bool:
    """
    Check if the text is in the line, considering case sensitivity.
    """
    if case_sensitive:
        return text in line
    else:
        return text.lower() in line.lower()

class SearchResultItem:
    """
    Class to represent the search result.
    """
    def __init__(self, file_full_name: str):
        self.file_full_name = file_full_name
        self.size_kb = os.path.getsize(file_full_name) / 1024 if os.path.exists(file_full_name) else 0
        self.file_name = os.path.basename(file_full_name)
        self.directory = os.path.dirname(file_full_name)
        self.hits = []

    def __repr__(self):
        return f"SearchResultItem(file_full_name={self.file_full_name}, file_name={self.file_name}, " \
               f"directory={self.directory}, size={self.size}, hits={self.hits})"
    
    def __eq__(self, other):
        if isinstance(other, str):
            return self.file_full_name == other
        return isinstance(other, self.__class__) and self.file_full_name == other.file_full_name
    
    def __hash__(self):
        return hash(self.file_full_name)
    
    def add_hit(self, line_number: int, line_content: str, hits: int):
        """
        Add a hit to the search result item.
        """
        self.hits.append({"line_number": line_number, "line_content": line_content, "hits": hits})
