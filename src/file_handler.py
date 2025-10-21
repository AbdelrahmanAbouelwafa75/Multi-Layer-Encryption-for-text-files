import os

class FileHandler:
    @staticmethod
    def read_file(file_path):
        """Read content from a file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except Exception as e:
            raise IOError(f"Error reading file: {str(e)}")
    
    @staticmethod
    def write_file(file_path, content):
        """Write content to a file"""
        try:
            with open(file_path, 'w', encoding='utf-8') as file:
                file.write(content)
            return True
        except Exception as e:
            raise IOError(f"Error writing to file: {str(e)}")
    
    @staticmethod
    def get_file_list(directory='.', extension='.txt'):
        """Get a list of files with the specified extension in the directory"""
        file_list = []
        for file in os.listdir(directory):
            if file.endswith(extension) and os.path.isfile(os.path.join(directory, file)):
                file_list.append(file)
        return file_list
    
    @staticmethod
    def get_default_output_filename(input_file, operation):
        """Generate a default output filename based on the input file and operation"""
        filename, extension = os.path.splitext(input_file)
        return f"{filename}_{operation}{extension}"