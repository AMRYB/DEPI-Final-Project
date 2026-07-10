import os
import requests
from datetime import datetime
from typing import List, Dict

class SatelliteAPIConnector:

    def __init__(self, provider: str):
        self.provider = provider.lower()
        self.base_url, self.token = self._authenticate()

    def _authenticate(self) -> tuple:
        if self.provider == 'sentinel':
            return self._auth_sentinel()
        elif self.provider == 'maxar':
            return self._auth_maxar()
        elif self.provider == 'planet':
            return self._auth_planet()
        else:
            raise ValueError(f'Unsupported provider: {self.provider}')

    def _auth_sentinel(self) -> tuple:
        url = 'https://services.sentinel-hub.com'
        token_url = f'{url}/oauth/token'
        resp = requests.post(token_url, data={'grant_type': 'client_credentials', 'client_id': os.getenv('SENTINEL_HUB_CLIENT_ID'), 'client_secret': os.getenv('SENTINEL_HUB_CLIENT_SECRET')})
        resp.raise_for_status()
        return (url, resp.json()['access_token'])

    def _auth_maxar(self) -> tuple:
        return ('https://api.maxar.com', os.getenv('MAXAR_API_KEY'))

    def _auth_planet(self) -> tuple:
        return ('https://api.planet.com', os.getenv('PLANET_API_KEY'))

    def search_tiles(self, bbox: List[float], start_date: str, end_date: str, max_cloud_cover: float=20.0) -> List[Dict]:
        headers = {'Authorization': f'Bearer {self.token}'}
        payload = {'bbox': bbox, 'datetime': f'{start_date}/{end_date}', 'query': {'eo:cloud_cover': {'lt': max_cloud_cover}}}
        resp = requests.post(f'{self.base_url}/api/v1/search', json=payload, headers=headers)
        resp.raise_for_status()
        return resp.json().get('features', [])

    def download_tile(self, tile_id: str, output_path: str) -> str:
        headers = {'Authorization': f'Bearer {self.token}'}
        resp = requests.get(f'{self.base_url}/api/v1/tiles/{tile_id}', headers=headers, stream=True)
        resp.raise_for_status()
        with open(output_path, 'wb') as f:
            for chunk in resp.iter_content(chunk_size=8192):
                f.write(chunk)
        return output_path
if __name__ == '__main__':
    connector = SatelliteAPIConnector('sentinel')
    tiles = connector.search_tiles(bbox=[31.1, 30.0, 31.3, 30.1], start_date='2026-04-01', end_date='2026-04-23', max_cloud_cover=10.0)
    print(f'Found {len(tiles)} tiles')
