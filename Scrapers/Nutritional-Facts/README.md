# Nutritional Facts
Use this script to retrieve the nutritional information of your favorite food items!

## Setup instructions
### Packages
- Install all required packages using this `pip install -r requirements.txt`.

### API Key
- Before you run the script you will need to receive a CalorieNinja API Key.
- To do this go to the [CalorieNinja](https://calorieninjas.com/register) website and create an account, which is completely free.
- Once you have made an account you can receive a free API-Key by navigating through the tabs and generating one.
- Once you have received an API Key, set it as an environment variable before running the script:

```bash
export CALORIENINJAS_API_KEY="your-key"      # macOS / Linux
setx CALORIENINJAS_API_KEY "your-key"        # Windows (open a new terminal afterwards)
python nutrition.py
```

Type a food (or several, e.g. `2 eggs and toast`) at the prompt; type `q` to quit.

## Output
Here is an example use case of me using the script to find out the nutrition of chicken.

![Chicken example](image.png)

You can also be more specific

![Chicken Drumsticks example](image-1.png)

You can also do multiple food items at once

![Multiple food items example](image-2.png)

## Author(s)

Adithya Bollu

