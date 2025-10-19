with open("names.txt", "r") as file_object:
    while(line := file_object.readline()):
        print(line)
        
    #names_list = content.splitlines("\n")
    # print(f"Number of names: {len(names_list)}")