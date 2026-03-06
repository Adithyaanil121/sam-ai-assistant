import pandas as pd
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
#this is the beginning of the creation of dataset
data={
    "budget_lakhs": [6, 8, 12, 15, 20, 10, 7, 18],
    "family_size":[2, 4, 5, 5, 6, 3, 4, 5],
    "usage_type":[0, 1, 1, 1, 1, 0, 1, 1], #0=city  1=highway
    "car_type":["Hatchback", "Sedan", "SUV", "SUV", "SUV", "Hatchback", "Sedan", "SUV"]
}
df= pd.DataFrame(data)
print(df)

#this section is for differentiation input and output to be displayed
x= df[["budget_lakhs","family_size","usage_type"]]
y=df["car_type"]

#categorizing x and y here 
label_encoder =LabelEncoder()
y_encoded=label_encoder.fit_transform(y)

#machine learning begins here

#train under test data

x_train, x_test, y_train, y_test = train_test_split(x,y_encoded, test_size=0.25,random_state=42)
model= DecisionTreeClassifier(max_depth=3)
model.fit(x_train,y_train)

y_pred = model.predict(x_test)
accuracy = accuracy_score(y_test,y_pred)
print("Accuracy:", accuracy)

decoded_predictions= label_encoder.inverse_transform(y_pred)
print("Predicted car types:",decoded_predictions)

#here we train the model
model= DecisionTreeClassifier()
model.fit(x,y)

#the part where prediction part occurs
new_customer=[[9, 4, 1]]
prediction=model.predict(new_customer)
print("predicted outcome:",prediction[0])

def recommend_car(budget,family_size,usage_type):
    """
    budget: int or float(in lakhs)
    family_size: int
    usage_type: 0=city , 1= highway
    """
    if budget<=0:
        return "inavlid input", "budget must be positive"
    if family_size<=0:
        return "invalid input", "family_size must be positive"
    if usage_type not in [0,1]:
        return "invalid input", "usage_type must be either 0 or 1"
    
    #prediction
    input_data=[[budget,family_size,usage_type]]
    prediction= model.predict(input_data)[0]

    #explanation
    explanation=(
        f"Based on budget of {budget} lakhs,"
        f"family size{family_size},"
        f"and {"highway" if usage_type==1 else "city"}usage,"
        f"the recommended car type is {prediction}."
    )
    return prediction, explanation

budget= float(input("enter your budget(in lakhs):"))
family_size = int(input("Enter your family size:"))
usage_type=int(input("enter usage type (0=city, 1= highway):"))
result , explanation =recommend_car(budget,family_size,usage_type)
print("\n result",result)
print("explanation",explanation)

tree_rules=export_text(model,feature_names=list(x.columns))
print(tree_rules)
