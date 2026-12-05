"""Plot calculated water-budget evidence without generating new simulation state."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def plot(report_path: Path, output_path: Path) -> None:
    """Show tank inventory and unmet demand for each declared scenario."""
    report=json.loads(report_path.read_text())
    scenarios=report['scenarios']
    fig,axes=plt.subplots(len(scenarios),2,figsize=(12,2.3*len(scenarios)),squeeze=False)
    for row,scenario in enumerate(scenarios):
        daily=scenario['daily'];days=[d['day'] for d in daily]
        axes[row,0].plot([0]+days,[daily[0]['start_storage_l']]+[d['end_storage_l'] for d in daily],color='#268ac0',marker='.',linewidth=2)
        axes[row,0].set_title(scenario['id']+' — tank inventory',loc='left',fontsize=11)
        axes[row,0].set_ylabel('Litres');axes[row,0].set_ylim(bottom=0)
        axes[row,1].bar(days,[d['unmet_net_demand_l'] for d in daily],color='#c44b38')
        axes[row,1].set_title('Unmet net irrigation demand',loc='left',fontsize=11)
        axes[row,1].set_ylabel('Litres/day');axes[row,1].set_ylim(0,145)
        for ax in axes[row]:
            ax.set_xlabel('Scenario day');ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
            ax.spines[['top','right']].set_visible(False)
    fig.suptitle('Faux Cap space: water-budget sensitivity scenarios\nSynthetic inputs • conditional nominal delivery • no crop-growth or hydraulic solve',fontsize=14,y=.995)
    fig.tight_layout(rect=[0,0,1,.965]);fig.savefig(output_path,dpi=150);plt.close(fig)


def main() -> None:
    """Render a saved report to a standalone PNG."""
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('report',type=Path);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();plot(args.report,args.output)


if __name__ == '__main__':
    main()
