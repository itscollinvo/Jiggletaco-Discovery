import random

def get_discovery_recommendations(sp, seed_track_ids, limit=20):
    """
    DISCOVERY 2025: Uses 'Playlist Co-occurrence' logic.
    Finds public playlists containing your seed track and 
    returns other tracks from those same collections.
    """
    try:
        # 1. Get the name of your first track to search for context
        seed_track = sp.track(seed_track_ids[0])
        query = f'"{seed_track["name"]}" {seed_track["artists"][0]["name"]}'
        
        # 2. Search for 8 public playlists containing this song
        playlist_search = sp.search(q=query, type='playlist', limit=8)
        playlists = playlist_search['playlists']['items']
        
        all_potential_tracks = []
        
        # 3. Pull tracks from these human-curated playlists
        for pl in playlists:
            try:
                # Grab a few tracks from each found playlist
                pl_tracks = sp.playlist_tracks(pl['id'], limit=25, fields="items(track(id, name, artists))")['items']
                for item in pl_tracks:
                    t = item.get('track')
                    # Ensure track exists and isn't already in the seed list
                    if t and t['id'] and t['id'] not in seed_track_ids:
                        all_potential_tracks.append({
                            "track_name": t['name'],
                            "artists": ", ".join([a['name'] for a in t['artists']]),
                            "track_id": t['id']
                        })
            except Exception:
                continue 
        
        # 4. Return unique random results
        random.shuffle(all_potential_tracks)
        unique_recs = {v['track_id']: v for v in all_potential_tracks}.values()
        return list(unique_recs)[:limit]

    except Exception as e:
        print(f"Error in model logic: {e}")
        return []