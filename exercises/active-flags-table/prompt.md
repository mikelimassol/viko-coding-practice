A program has some switches, called flags. Each flag is either on or off, and each one that is on adds to the **load** of the computer. The testers go through all the settings, one after another, and want to plan how much work that is.

A setting is written as **one whole number**. Flag 0 adds 1 to this number if it is on, flag 1 adds 2, flag 2 adds 4, flag 3 adds 8 and so on. So setting 5 means that the flags 0 and 2 are on, and all the others are off.

## Your task

`loads[i]` is the load of flag `i` when it is on. The load of a setting is the sum for all its flags that are on.

Each range is `[first, last]` and stands for all the settings from `first` to `last`, with both of them included. Return a list with the **total load of all the settings** in each range.

- With all flags off, setting 0 has a load of 0.
- The ranges are in no particular order, may overlap, and can be very long.
