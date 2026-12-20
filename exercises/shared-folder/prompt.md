A backup program gets a list of files. Instead of one long path for every file, it wants to show only once which folder they all have in common.

## Your task

`paths` holds the full path of every file, such as `/home/ann/notes.txt`. Return the path of the **deepest folder** that has all the files in it, either directly or in a folder further down.

- The last name of a path is the file, so it is never part of the answer, not even if there is only one path.
- A folder is only shared if its **whole name** is the same. Upper and lower case are different.
- The answer doesn't end with a `/`. Only the top folder, which has everything in it, is written as `/`.
- The same path can be in the list more than once.
