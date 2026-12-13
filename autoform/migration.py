"""Validate and re-encrypt schema 1 into a new file; never migrate in place."""
import argparse,getpass
from .profile import Profile

def copy_verified(source,destination,password):
    profile=Profile.open(source,password)
    # New object intentionally has no revision for the source.
    Profile(profile.data).save(destination,password)
    return Profile.open(destination,password).data==profile.data

def main():
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('destination');a=p.parse_args()
    if input('Criar novo cofre sem alterar o original? Digite SIM: ')!='SIM':return
    if not copy_verified(a.source,a.destination,getpass.getpass('Senha: ')):raise RuntimeError('Verificação falhou')
    print('Cópia validada; schema 1 preservado.')
if __name__=='__main__':main()
