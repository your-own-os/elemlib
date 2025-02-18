
class DefaultCachedElementPart(CachedElementPartBase):

    def __init__(self, element, part_id, dir):
        super().__init__(element, part_id)
        self._dir = dir

    def is_exclusive_part(self):
        return True

    def is_void_part(self):
        return False

    def get_embed_parts(self):
        return []

    def get_dir(self):
        return self._dir

    def is_update_needed(self):
        return False
