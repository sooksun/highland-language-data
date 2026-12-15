"""Create pilot accounts without default credentials. Passwords are never echoed."""
import argparse,getpass
from app.main import add_user,initialize
def main():
 p=argparse.ArgumentParser()
 p.add_argument('username');p.add_argument('--name',required=True);p.add_argument('--role',choices=['contributor','reviewer','admin'],required=True);p.add_argument('--language',choices=['ahk','lhu','all'],required=True)
 args=p.parse_args();pw=getpass.getpass('Password (min 12): ');confirm=getpass.getpass('Confirm password: ')
 if pw!=confirm:p.error('Passwords did not match')
 add_user(args.username,args.name,pw,args.role,args.language)
 print('Created account',args.username)
if __name__=='__main__':main()
