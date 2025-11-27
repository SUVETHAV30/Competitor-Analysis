import json
import pandas as pd

# Read JSON file
json_file_path = r"..\..\discovered_brand_tree.json"

try:
    with open(json_file_path, 'r') as file:
        json_data = json.load(file)
    
    print(f"Successfully loaded: {json_file_path}\n")
    print("="*100)
    
    # Convert brand_info insights to table
    if "brand_info" in json_data and "insights" in json_data["brand_info"]:
        insights = json_data["brand_info"]["insights"]
        
        # Create insights table
        insights_data = [
            ["Total Categories", insights.get("total_categories", 0)],
            ["Total Products", insights.get("total_products", 0)]
        ]
        
        # Add categories by level
        if "categories_by_level" in insights:
            for level, count in insights["categories_by_level"].items():
                insights_data.append([f"{level} Categories", count])
        
        insights_df = pd.DataFrame(insights_data, columns=["Metric", "Value"])
        
        print("\nBRAND INSIGHTS TABLE:")
        print("="*100)
        print(insights_df.to_string(index=False))
        print("="*100)
    
    # Convert categories to table
    if "categories" in json_data:
        categories_list = []
        for cat_id, cat_data in json_data["categories"].items():
            categories_list.append({
                "Name": cat_data.get("name", ""),
                "Level": cat_data.get("level", ""),
                "Parent": cat_data.get("parent", ""),
                "Product Count": cat_data.get("product_count", 0),
                "URL": cat_data.get("url", "")
            })
        
        if categories_list:
            categories_df = pd.DataFrame(categories_list)
            
            print("\n\nCATEGORIES TABLE:")
            print("="*100)
            print(categories_df.to_string(index=False))
            print("="*100)
            
            # Print summary
            print(f"\n\nSUMMARY:")
            print(f"Total categories found: {len(categories_list)}")
            print(f"Total products across all categories: {categories_df['Product Count'].sum()}")
            
    print("\n" + "="*100)
    print("Tables displayed successfully!")

except FileNotFoundError:
    print(f"Error: File '{json_file_path}' not found!")
    print("Please update the 'json_file_path' variable with your actual JSON file name.")
except json.JSONDecodeError as e:
    print(f"Error: Invalid JSON format - {e}")
except Exception as e:
    print(f"Error: {e}")