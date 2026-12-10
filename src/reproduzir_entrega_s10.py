"""Reprodução integrada: frentes oficiais S5 e proposta S10 sobre o case V1."""
from pathlib import Path
import os
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]

def main():
    env=os.environ.copy()
    for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','LOKY_MAX_CPU_COUNT']:
        env[name]='1'
    for script in ['reproduzir_entrega_s5.py','analise_s10.py','exportar_entrega_s10.py','exportar_deck_s10.py']:
        subprocess.run([sys.executable,str(ROOT/'src'/script)],cwd=ROOT,env=env,check=True)
    print('Reprodução S10 concluída. Aprovação humana e deliberações do grupo continuam pendentes.')

if __name__=='__main__':main()
