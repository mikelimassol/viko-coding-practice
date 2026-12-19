All the old buildings in a street have to be demolished, one after another. While the workers are busy with a building, the street is closed on both sides of it: as far as the **nearest building that is still standing**, or to the end of the street if there is none.

Closing the street is expensive: each metre costs 1 coin per day. The order of the work makes a big difference.

## Your task

The street goes from 0 to `length`, in metres. Each building is `[position, days]`: where it stands, and how many days its demolition takes. Return the **lowest total cost** for demolishing all of them.

- A building costs `days * (right - left)`, where `left` and `right` are the positions of the nearest buildings on both sides that are still standing. If there is none, it is 0 on the left and `length` on the right.
- A building takes up no room itself. Once it is down, the street is free there.
- If there are no buildings, the cost is 0.
