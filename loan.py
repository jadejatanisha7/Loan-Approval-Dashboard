import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

df = pd.read_csv("Loan_Dataset.csv")
#print(df.columns)

#1. Annual Income VS Loan Amount Requested(Scatter)

s = df.sample(2000, random_state=1)
plt.scatter(s["Annual_Income"], s["Loan_Amount_Requested"], color="orange" ,s=5)
plt.title("Income vs Loan Amount Requested")
plt.xlabel("Annual Income")
plt.ylabel("Loan Amount Requested")
plt.show()




#2. Average Loan Amount Requested by Credit Score Range(Bar Chart)

bins = [300, 400, 500, 600, 700, 800, 851]
labels = ["300-399", "400-499", "500-599", "600-699", "700-799", "800-850"]

df["Score Range"] = pd.cut(df["Credit_Score"], bins=bins, labels=labels, right=False)
avg = df.groupby("Score Range", observed=False)["Loan_Amount_Requested"].mean()
ax = avg.plot(kind="bar", color="brown", edgecolor="black", figsize=(9,5))
ax.bar_label(ax.containers[0], fmt="%.0f", padding=3)
ax.set_title("Average Loan Amount Requested by Credit Score Range")
ax.set_xlabel("Credit Score Range")
ax.set_ylabel("Average Loan Amount($)")
plt.xticks(rotation=0)
plt.tight_layout()
plt.show()



#3. Loan purpose VS Loan Term (stacked bar)

bins = [0, 60, 120, 180, 240]
labels = ["1-5yrs", "5-10yrs", "10-15yrs", "15-20yrs"]  

df["Term_Band"] = pd.cut(df["Loan_Term"], bins=bins, labels=labels, right=False)

cross = pd.crosstab(df["Loan_Purpose"], df["Term_Band"])
cross = cross.loc[cross.sum(axis=1).sort_values(ascending=False).index]

ax = cross.plot(kind="bar", stacked=True, figsize=(10, 6),edgecolor="white",
                color=["Crimson", "indigo", "navy", "maroon"])

plt.title("Loan Purpose VS Loan Term")
plt.xlabel("Loan Purpose")
plt.ylabel("No. of Loan")
plt.xticks(rotation=0)
plt.legend(title="Loan Term", loc="upper right")
plt.tight_layout()
plt.show()




#4. Credit Score by Age(Bar Chart)

age_bins = [18, 25, 35, 45, 55, 65, 100]
age_labels = ["18-24", "25-34", "35-44", "45-54", "55-64", "65+"]

df["Age Group"] = pd.cut(df["Age"], bins=age_bins, labels=age_labels, right=False)
avg = df.groupby("Age Group", observed=False)["Credit_Score"].mean()
ax = avg.plot(kind="bar", color="purple", edgecolor="black", figsize=(9,5))
ax.bar_label(ax.containers[0], fmt="%.0f", padding=3)
plt.title("Credit Score by Age")
plt.xlabel("Age")
plt.ylabel("Credit Score")
plt.xticks(rotation=0)
plt.tight_layout()
plt.show()



#5. Approval Rate by age(Line chart)

age_bins = [18, 25, 35, 45, 55, 65, 100]
age_labels = ["18-24", "25-34", "35-44", "45-54", "55-64", "65+"]

df["Age Group"] = pd.cut(df["Age"], bins=age_bins, labels=age_labels, right=False)
rate = df.groupby("Age Group", observed=False)["Loan_Approval_Status"].mean() * 100
ax = rate.plot(kind="line", marker="o", color="teal", figsize=(9,5))
for x, y in enumerate(rate):
    ax.annotate(f"{y:.0f}%", (x, y), textcoords="offset points", xytext=(0, 6), ha="center")
plt.title("Approval Rate by Age")
plt.xlabel("Age")
plt.ylabel("Approval Rate(%)")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.show()



#6. Loan Type VS Loan Purpose(Bar Chart-horizontal)

counts = pd.crosstab(df["Loan_Purpose"], df["Loan_Type"])   

ax = counts.plot(kind="barh", figsize=(9, 5), edgecolor="lightpink",
                color=["turquoise", "coral"])

plt.title("Loan Type VS Loan Purpose")
plt.xlabel("No. Of Loans")
plt.ylabel("Loan Purpose")
plt.legend(title="Loan Type")
plt.tight_layout()
plt.show()



#7. Loan Approval by Gender(Pie Chart)

df["Status"] = df["Loan_Approval_Status"].map({0: "Rejected", 1: "Approved"}) 

counts = pd.crosstab(df["Status"], df["Gender"])
counts = counts.loc[["Approved", "Rejected"]]

combo = counts.stack()                                   
labels = [f"{gender} - {status}" for status, gender in combo.index]


plt.figure(figsize=(10, 5))

plt.pie(combo,
        labels=labels,
        autopct="%1.1f%%",
        startangle=90,
        colors=["orchid", "magenta", "purple", "lavender"],
        wedgeprops={"edgecolor": "white"},
        textprops={"fontsize": 11})
plt.title("Loan Approval by Gender", fontsize=14, fontweight="bold")
plt.tight_layout()
plt.show()




#8. Heatmap Correlation

data = df.copy()
data["Gender"] = data["Gender"].map({"Male": 0, "Female": 1})
data["Loan_Type"] = data["Loan_Type"].map({"Secured": 0, "Unsecured": 1})

cols = ["Loan_Approval_Status", "Credit_Score", "Annual_Income",
        "Total_Existing_Loan_Amount", "Existing_Loans", "Monthly_Expenses",
        "Age", "Gender", "Loan_Type"]   

corr = data[cols].corr()

plt.figure(figsize=(10, 8))
plt.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
plt.colorbar(label="Correlation")
plt.xticks(range(len(cols)), cols, rotation=45, ha="right")
plt.yticks(range(len(cols)), cols)

for i in range(len(cols)):
    for j in range(len(cols)):
        plt.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center", fontsize=9)

plt.title("Correlation Heatmap: Key Loan Variables", fontsize=14, fontweight="bold")
plt.tight_layout()
plt.show()




#9. Occupation Type (Donut Chart) 

counts = df["Occupation_Type"].value_counts()
plt.pie(counts, labels=counts.index, autopct="%1.1f%%", wedgeprops={"width": 0.4}, colors=["khaki", "chocolate", "tomato", "indigo"])
plt.title("Occupation Type")
plt.show()




#10. Approval rate by credit score band(Line Chart)

bands = pd.cut(df["Credit_Score"], bins=[299, 450, 550, 650, 750, 850])
rate = df.groupby(bands, observed=True)["Loan_Approval_Status"].mean() * 100 
plt.plot(rate.index.astype(str), rate.values, marker="o", color="darkblue")
plt.title("Approval Rate by Credit Score Band")
plt.xlabel("Credit Score Band")
plt.ylabel("Approval Rate (%)")
plt.show()




#11. Average credit score by employment status and education(Grouped Bar Chart)

pv = df.pivot_table(index="Employment_Status", columns="Education", values="Credit_Score", aggfunc="mean")
pv.plot(kind="bar",color=["gold", "orange", "red"], edgecolor="white")
plt.title("Average Credit Score by Employment and Education")
plt.ylabel("Credit Score")
plt.ylim(pv.min().min() - 20, pv.max().max() + 20)
plt.xticks(rotation=0)
plt.show()




#12. Credit score vs interest rate (scatter)

s = df.sample(2000, random_state=1)
plt.scatter(s["Credit_Score"], s["Interest_Rate"], color="cyan", s=5)
plt.title("Credit Score vs Interest Rate")
plt.xlabel("Credit Score")
plt.ylabel("Interest Rate (%)")
plt.show()




#13. Total loan amount requested by purpose(Pie Charts)

avg_amount = df.groupby('Loan_Purpose')['Loan_Amount_Requested'].sum()

labels = [f'{p}\n${v:,.0f}' for p, v in avg_amount.items()]

plt.pie(avg_amount, labels=labels, autopct='%1.1f%%', startangle=90,
        colors=["darksalmon", "palevioletred", "indianred", "rosybrown"], wedgeprops={'edgecolor': 'white'})
plt.title('Total Loan Amount Requested by Purpose')
plt.show()

