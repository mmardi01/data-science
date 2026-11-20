import pandas as pd
import matplotlib.pyplot as plt

def hist_test():
    test_df = pd.read_csv('../Test_knight.csv')
    fig, axs = plt.subplots(6, 5, figsize=(22,20))
    test_df.hist(
        ax=axs,
        bins=40,
        color='g'
    )

    for ax in axs.flat:
       ax.grid(False)
       ax.legend(['Knight'])
    
    fig.savefig(
        'hist.png',
        dpi=300,
        bbox_inches="tight"
    )

def hist_train():
    train_df = pd.read_csv('../Train_knight.csv')
    jedi = train_df[train_df['knight'] == 'Jedi']
    sith = train_df[train_df['knight'] == 'Sith']
    fig, axs = plt.subplots(6, 5, figsize=(22,20))
    skills = train_df.drop(columns=['knight']).columns
    for index, ax in enumerate(axs.flat):
        ax.hist(
            jedi[skills[index]],
            bins=40,
            alpha=0.5,
            color='blue',
            label='Jedi'
        )

        ax.hist(
            sith[skills[index]],
            bins=40,
            alpha=0.5,
            color='red',
            label='Sith'
        )
        ax.set_title(skills[index])
        ax.legend()
    fig.savefig(
            'hist.png',
            dpi=300,
            bbox_inches="tight"
        )

def main():
    hist_test()
    hist_train()

if __name__ == "__main__":
    main()