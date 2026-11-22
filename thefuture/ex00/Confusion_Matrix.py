import pandas as pd
import seaborn as sns
import numpy as np
import sys
import matplotlib.pyplot as plt    

def confusion_matrix_2(y_true, y_pred):

    confusion = pd.DataFrame({
        "prediction": y_pred,
        "is_pred": y_true == y_pred,
    })


    conditions = [
        (confusion['prediction'] == "Jedi") & confusion['is_pred'],
        (confusion['prediction'] == "Jedi") & (confusion['is_pred'] == False),
        (confusion['prediction'] == "Sith") & confusion['is_pred'],
        (confusion['prediction'] == "Sith") & (confusion['is_pred'] == False),
    ]
    choices = ['TP', 'FP', 'TN', 'FN']
    res = np.select(conditions, choices, default='')
    TP = np.count_nonzero(res == "TP")
    FN = np.count_nonzero(res == "FN")
    FP = np.count_nonzero(res == "FP")
    TN = np.count_nonzero(res == "TN")

    return np.array([[TP, FN],[FP, TN]])

def classification_report_2(y_true, y_pred):
    ([TP, FN],[FP, TN]) = confusion_matrix_2(y_true, y_pred)
    ACC =  round((TP + TN) / (TP + TN + FP + FN), 2)

    # Positive Precision:
    # Of all the observations predicted as Jedi, how many are actually Jedi?
    PP =  round(TP / (TP + FP), 2)

    # Positive Recall:
    # Of all the observations that are actually Jedi, how many did we correctly predict as Jedi?
    RP =  round(TP / (TP + FN), 2)

    # Negative Precision:
    # Of all the observations predicted as Sith, how many are actually Sith?
    NP =  round(TN / (TN + FN), 2)
    
    # Negative Recall:
    # Of all the observations that are actually Sith, how many did we correctly predict as Sith?
    NR =  round(TN / (TN + FP), 2)

    # Positive F1-score:
    # Harmonic mean of Jedi precision and Jedi recall.
    # Measures the balance between correctly identifying Jedi and avoiding false Jedi predictions.
    F1P = round(2*((PP * RP) / (PP + RP)), 2)

    # Negative F1-score:
    # Harmonic mean of Sith precision and Sith recall.
    # Measures the balance between correctly identifying Sith and avoiding false Sith predictions. 
    F1N = round(2*((NP * NR) / (NP + NR)), 2)
    classification = pd.DataFrame([[PP,RP,F1P,TP + FN],[NP,NR,F1N,TN + FP]], columns=['precision', 'recall', 'f1-score', 'total'], index=['Jedi', 'Sith'] )
    print(classification.to_string())
    print("accuracy                    ", ACC, "  ",TP + FN + TN + FP)
def main():
    if len(sys.argv) != 3:
        print(f"Error: BAD ARGS")
        sys.exit(1)
    try:
        predictions = pd.read_csv(sys.argv[1], header=None)[0]
        truth = pd.read_csv(sys.argv[2], header=None)[0]
        classification_report_2(truth, predictions)
        cm = confusion_matrix_2(truth, predictions)
        sns.heatmap(cm, 
                    annot=True,
        fmt="d",
        cmap="Blues")
        plt.savefig("Confusion_Matrix.png", dpi=300)
    except Exception as e:
        print("Unexpected error:", {e})
        sys.exit(1)
        
if __name__ == "__main__":
      main()