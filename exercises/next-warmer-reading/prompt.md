A weather station measures the temperature once every hour. The staff want to know, for every reading, how long it took until it got warmer. Sometimes the sensor was offline, and there is no reading for that hour.

## Your task

`readings` holds one value per hour, in hundredths of a degree, or `None` for an hour when the sensor was offline. For **every hour**, return **how many hours later the first warmer reading came**.

- An equal temperature is not warmer.
- Hours without a reading still count as time that passed.
- The result is `None` for an hour without a reading, and for a reading that nothing warmer follows.
