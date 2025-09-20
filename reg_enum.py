import sys
import argparse
import requests
import json

def get_args():
    parser = argparse.ArgumentParser(description='Description')

    parser.add_argument('--target_url', dest='thost', action='store',
                    type=str,
                    help='Host to enumerate')
    try:
        args = parser.parse_args()
        if len(sys.argv) == 1:
            raise Exception
    except Exception as e:
        print(e)
        parser.print_help(sys.stderr)
        exit()
    return args


class Enumerator:
    def __init__(self, t_host):
       self.t_host = t_host.rstrip('/')
       if not 'http' in self.t_host: self.t_host = f'http://{self.t_host}'
       self.sess = requests.Session()

    def list_repo(self):
       print(f'[*] Listing registry catalog [{self.t_host}]')
       result = self.sess.get(f'{self.t_host}/v2/_catalog').json()
       if 'repositories' in result.keys():
           print('[+] Registry exists:', result['repositories'])
       return result['repositories']

    def get_manifests(self, image):
       result = self.sess.get(f'{self.t_host}/v2/{image}/tags/list')
       return result.json()['tags']

    def get_manifest_data(self, image, tag):
       result = self.sess.get(f'{self.t_host}/v2/{image}/manifests/{tag}')
       return result.json()

if __name__ == '__main__':
    args = get_args()
    enum = Enumerator(args.thost)
    repos = enum.list_repo()
    print('='*32)
    for image_item in repos:
        print('='*32)
        tags = enum.get_manifests(image_item)
        print(f'[*] Image {image_item} tags:')
        for tag_item in tags:
            print(f'> tag: {tag_item}')
            tag_data = enum.get_manifest_data(image_item, tag_item)
            print(json.dumps(tag_data, indent=4))
