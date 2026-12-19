You have a drawer full of gift vouchers, and some of them have the same value. A shop accepts as many vouchers as you like for one purchase, but it gives no change, and **every voucher can be used only once**.

## Your task

`vouchers` lists the value of each voucher. Return **every combination of values that adds up to exactly `amount`**.

- A value can be in a combination as often as you have vouchers for it, and no more.
- Two combinations with the same values are the same, whichever vouchers they use. List each of them **once**, with its values from low to high.
- List combinations of **fewer vouchers first**. Those of the same size are sorted the way Python sorts lists.
- If nothing fits, return an empty list.
