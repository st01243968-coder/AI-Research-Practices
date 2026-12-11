"""Графіки за протоколом (п. 6). Мова підписів: 'uk' або 'en'."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

T = {
    "uk": {"seed": "Seed (запуск)", "acc": "Точність на тесті", "des_a": "Design A (поділ фіксований)",
           "des_b": "Design B (поділ змінюється)", "cond": "Умова", "pok": "Частка правильних висновків з одного запуску",
           "contrast": "Контраст", "mean_ci": "Середнє та 95 % інтервал", "hidden": "Кількість прихованих нейронів",
           "t1": "Розкид точності базової моделі E01 (30 seed)", "t2": "Точність за умовами",
           "t3": "Надійність одиничного запуску (парне порівняння за seed)", "t5": "RQ3: 2D кола, точність за кількістю нейронів",
           "strict": "строге правило", "tol": "толерантне правило", "step": "крок тесту 1/60"},
    "en": {"seed": "Seed (run)", "acc": "Test accuracy", "des_a": "Design A (fixed split)",
           "des_b": "Design B (split varies)", "cond": "Condition", "pok": "Share of correct single-run conclusions",
           "contrast": "Contrast", "mean_ci": "Mean and 95% interval", "hidden": "Number of hidden neurons",
           "t1": "Spread of base-model E01 accuracy (30 seeds)", "t2": "Accuracy by condition",
           "t3": "Reliability of a single run (paired by seed)", "t5": "RQ3: 2D circles, accuracy by number of neurons",
           "strict": "strict rule", "tol": "tolerant rule", "step": "test step 1/60"},
}


def fig_rq1(df, path, lang="uk"):
    t = T[lang]
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6), sharey=True)
    for ax, d, name in zip(axes, ("A", "B"), (t["des_a"], t["des_b"])):
        g = df[(df.condition == "E01") & (df.design == d)].sort_values("seed")
        ax.plot(g.seed, g.acc_test, "o", color="#1f77b4", ms=4)
        ax.axhline(g.acc_test.mean(), color="#555", ls="--", lw=1)
        ax.set_title(name, fontsize=10)
        ax.set_xlabel(t["seed"])
        ax.grid(alpha=0.3)
    axes[0].set_ylabel(t["acc"])
    fig.suptitle(t["t1"], fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def fig_conditions(summ, path, lang="uk"):
    t = T[lang]
    order = list(summ[summ.design == "A"].condition)
    fig, ax = plt.subplots(figsize=(9, 3.8))
    w = 0.38
    x = np.arange(len(order))
    for k, (d, col) in enumerate((("A", "#1f77b4"), ("B", "#ff7f0e"))):
        s = summ[summ.design == d].set_index("condition").loc[order]
        ax.errorbar(x + (k - 0.5) * w, s.acc_mean, yerr=[s.acc_mean - s.acc_ci_lo, s.acc_ci_hi - s.acc_mean],
                    fmt="o", ms=5, capsize=3, color=col, label=f"Design {d}")
    ax.set_xticks(x)
    ax.set_xticklabels(order)
    ax.set_xlabel(t["cond"])
    ax.set_ylabel(t["mean_ci"])
    ax.set_title(t["t2"], fontsize=11)
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def fig_pok(ct, path, lang="uk"):
    t = T[lang]
    c = ct[ct.contrast != "C10"]
    x = np.arange(len(c))
    fig, ax = plt.subplots(figsize=(8, 3.8))
    ax.bar(x - 0.2, c.P_ok_paired_strict, 0.4, label=t["strict"], color="#1f77b4")
    ax.bar(x + 0.2, c.P_ok_paired_tolerant, 0.4, label=t["tol"], color="#9ecae1")
    ax.axhline(0.90, color="#2ca02c", ls="--", lw=1)
    ax.axhline(0.70, color="#d62728", ls="--", lw=1)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{a}\n({b})" for a, b in zip(c.contrast, c["class"])])
    ax.set_ylim(0, 1.05)
    ax.set_xlabel(t["contrast"])
    ax.set_ylabel(t["pok"])
    ax.set_title(t["t3"], fontsize=11)
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def fig_rq3(df3, summ3, path, lang="uk"):
    t = T[lang]
    fig, ax = plt.subplots(figsize=(6, 3.8))
    rng = np.random.default_rng(0)
    for h, g in df3.groupby("hidden"):
        ax.plot(h + rng.uniform(-0.12, 0.12, len(g)), g.acc_test, ".", color="#9ecae1", ms=4)
    ax.errorbar(summ3.hidden, summ3.acc_mean, yerr=[summ3.acc_mean - summ3.ci_lo, summ3.ci_hi - summ3.acc_mean],
                fmt="o-", color="#1f77b4", capsize=3)
    ax.set_xlabel(t["hidden"])
    ax.set_ylabel(t["acc"])
    ax.set_title(t["t5"], fontsize=11)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)
