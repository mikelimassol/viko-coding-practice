A road goes round an island, and all of the island's petrol stations are along it. A shortage has left each of them with only a little fuel. You want to drive once around the whole island, and you are free to choose where to start.

## Your task

The stations are numbered from 0 in the direction in which you drive. `fuel[i]` is the number of litres you can get at station `i`, and `needed[i]` is how many litres the road **from station `i` to the next one** takes. After the last station comes station 0 again.

You start at one of the stations with an **empty tank**, take all the fuel at every station you come to, and end where you started. Return the number of the station to start from.

- The tank may be empty on arrival, but never before. It is big enough for all the fuel.
- If you can start from several stations, return the one with the **lowest number**.
- If there is none, return `None`.
