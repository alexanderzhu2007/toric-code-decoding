"""Rebuild summary and plots from paired counts without rerunning Monte Carlo."""
import csv
from pathlib import Path

import numpy as np
from scipy.stats import t
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from simulate import MAPS, PERMS, SHOTS, ALPHAS

BASE_DIR = Path(__file__).resolve().parent
blue, red = '#13638d', '#bd4826'


def load():
    d = np.genfromtxt(BASE_DIR / 'data' / 'instances.csv', names=True, delimiter=',')
    shape = (MAPS, PERMS, len(ALPHAS))
    idx = np.indices(shape)
    for key, expected in zip(('map','perm','alpha','shots'), (*idx[:2], ALPHAS[idx[2]], SHOTS)):
        np.testing.assert_allclose(d[key].reshape(shape), expected)
    results = {}
    for name, pair in [('mw','mw_uniform'), ('ml','ml_uniform'),
                       ('gap','ml_mw'), ('uniform_gap','uniform_ml_mw')]:
        a, b, both = [d[pair+'_'+k].reshape(shape)*100/SHOTS for k in ('a_only','b_only','both')]
        if name in ('mw','ml'):
            results[name] = a+both
            results[name+'_uniform'] = b+both
            results[name+'_delta'] = a-b
        else:
            results[name] = a-b
            suffix = '' if name == 'gap' else '_uniform'
            np.testing.assert_allclose(a+both, results['ml'+suffix])
            np.testing.assert_allclose(b+both, results['mw'+suffix])
    return results


def estimate(x):
    # One independent observation per map, including all reused trials.
    means = x.mean(axis=1)
    center = means.mean(axis=0)
    half = t.ppf(.975, MAPS-1)*means.std(axis=0, ddof=1)/np.sqrt(MAPS)
    return center, center-half, center+half


def draw(ax, values, label, color, dashed=False):
    y, lo, hi = estimate(values)
    ax.fill_between(ALPHAS, lo, hi, color=color, alpha=.12, lw=0)
    ax.plot(ALPHAS, y, '--' if dashed else '-', marker=None if dashed else 'o',
            ms=4, color=color, label=label, lw=1.7)


def figure(title):
    fig, axes = plt.subplots(1, 2, figsize=(11, 5))
    fig.subplots_adjust(left=.08, right=.98, top=.78, bottom=.22, wspace=.27)
    fig.text(.08,.91,title, fontsize=17, weight='bold', color='#19314a')
    fig.text(.08,.85, f'L = 3   /   2 noisy rounds + perfect readout   /   {MAPS} maps × {PERMS} shuffles   /   {SHOTS:,} histories per map')
    for ax in axes:
        ax.set(xlabel='Miscalibration α', xlim=(-.02,1.02))
        ax.spines[['right','top']].set_visible(False)
        ax.grid(axis='y', alpha=.22)
    fig.text(.08,.04,'Shading shows pointwise 95% intervals for the mean across independent maps. Lines connect sampled settings.', fontsize=9)
    return fig, axes


def main():
    data = load()
    with open(BASE_DIR / 'data' / 'summary.csv','w',newline='') as out:
        writer = csv.writer(out)
        writer.writerow(['alpha','metric','mean','lower95','upper95'])
        for key, values in data.items():
            for alpha, row in zip(ALPHAS, zip(*estimate(values))):
                writer.writerow([round(alpha,3), key, *np.round(row,6)])

    fig, (left,right) = figure('How much does calibration improve decoding?')
    for key, name, color in [('mw','MWPM',blue), ('ml','Logical MAP',red)]:
        draw(left, data[key], name, color)
        draw(left, data[key+'_uniform'], name+' uniform',color,True)
        draw(right, data[key+'_delta'], name,color)
    left.set_ylabel('Logical failure probability (%)')
    right.set_ylabel('Change from own uniform baseline (pp)')
    right.axhline(0, color='black', lw=.9)
    for ax in (left,right):
        ax.legend(frameon=False, fontsize=9, loc='upper left')
    fig.savefig(BASE_DIR / 'figures' / 'comparison.png',dpi=180)

    fig, (left,right) = figure('Decoder choice and variation between hardware maps')
    draw(left, data['gap'], 'Interpolated rates',red)
    draw(left, data['uniform_gap'], 'Uniform rates',blue,True)
    left.set_ylabel('Logical MAP minus MWPM (pp)')
    left.legend(frameon=False, fontsize=9)
    for curve in data['ml_delta'].mean(axis=1):
        right.plot(ALPHAS,curve,color=blue,alpha=.18,lw=1)
    draw(right, data['ml_delta'], 'Logical MAP mean',red)
    right.set_ylabel('Change from uniform logical MAP (pp)')
    right.plot([],[],color=blue,alpha=.6,label='One map, averaged over shuffles')
    right.legend(frameon=False, fontsize=9, loc='upper left')
    for ax in (left,right):
        ax.axhline(0, color='black', lw=.9)
    fig.savefig(BASE_DIR / 'figures' / 'variation.png',dpi=180)

    fig, axes = figure('Where does the advantage over uniform decoding disappear?')
    for ax, key, name, color in zip(axes, ('mw_delta','ml_delta'), ('MWPM','Logical MAP'), (blue,red)):
        values = data[key]
        offsets = np.linspace(-.013,.013,MAPS*PERMS)
        for k in (6,7,8,9):
            ax.scatter(ALPHAS[k]+offsets, values[:,:,k].ravel(), s=7, alpha=.2, color=color)
        y, lo, hi = estimate(values)
        ax.axhline(0, color='black', lw=.9)
        ax.errorbar(ALPHAS, y, yerr=[y-lo,hi-y], fmt='o', color='black', capsize=5, ms=4)
        ax.set(xlim=(.55,.95), xticks=ALPHAS[6:10], ylabel=name+' change from uniform (pp)')
    axes[1].sharey(axes[0])
    axes[0].set_ylim(-3.5, 11.5)
    fig.texts[-1].set_text('Each coloured dot represents one map and shuffle. Black points show means with pointwise 95% intervals across maps.')
    fig.savefig(BASE_DIR / 'figures' / 'crossover.png',dpi=180)


if __name__ == '__main__':
    main()
