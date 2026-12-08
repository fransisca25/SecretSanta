import pathlib


folder_path = pathlib.Path("C:\\Users\\fcel2\\OneDrive\\바탕 화면\\THUMBNAILS")

counter = 0

for file_name in sorted(folder_path.glob("*.png")):
    new_name = f"{counter}"
    file_name.rename(f"folder_path\\new_name")
    counter += 1
