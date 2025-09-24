def _save_rewards(self):
    import json, pathlib, os
    path = pathlib.Path(self._file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(self.player_rewards, f)
        f.flush()           # flush Python buffer
        os.fsync(f.fileno()) # commit to disk immediately
