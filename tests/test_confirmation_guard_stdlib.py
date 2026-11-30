import importlib.util
from pathlib import Path
import tempfile
import unittest

# Import the real guard without importing the numerical ca_jepa package.
SOURCE=Path(__file__).parent/'confirmation_guard.py'
if not SOURCE.is_file():SOURCE=Path(__file__).resolve().parents[1]/'src/ca_jepa/confirmation_guard.py'
spec=importlib.util.spec_from_file_location('tested_confirmation_guard',SOURCE)
guard=importlib.util.module_from_spec(spec);spec.loader.exec_module(guard)


class Consumption(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        guard.CONSUMPTION_DIR=Path(self.temp.name)/'registry'

    def test_protocol_relocation_and_model_change_do_not_reopen_cohort(self):
        guard.claim_consumption('cohort','a'*64,'b'*64)
        with self.assertRaises(FileExistsError):guard.claim_consumption('cohort','a'*64,'c'*64)

    def test_renamed_cohort_cannot_reuse_same_outcome(self):
        guard.claim_consumption('cohort','a'*64,'b'*64)
        with self.assertRaises(FileExistsError):guard.claim_consumption('renamed','a'*64,'c'*64)

    def test_different_cohort_and_outcome_can_be_claimed(self):
        guard.claim_consumption('first','a'*64,'b'*64)
        guard.claim_consumption('second','c'*64,'d'*64)
        self.assertEqual(len(list(guard.CONSUMPTION_DIR.glob('*.json'))),4)

    def test_interrupted_lock_refuses_claim(self):
        guard.CONSUMPTION_DIR.mkdir();(guard.CONSUMPTION_DIR/'active_claim.lock').mkdir()
        with self.assertRaises(FileExistsError):guard.claim_consumption('cohort','a'*64,'b'*64)
        self.assertEqual(list(guard.CONSUMPTION_DIR.glob('*.json')),[])

    def test_bad_digest_refuses_before_registry_creation(self):
        with self.assertRaises(ValueError):guard.claim_consumption('cohort','z'*64,'b'*64)
        self.assertFalse(guard.CONSUMPTION_DIR.exists())

    def test_partial_marker_write_retains_lock_for_manual_reconciliation(self):
        original=guard._write_marker
        calls=[]
        def interrupted(path,payload):
            calls.append(path)
            if len(calls)==2:raise OSError('simulated interrupted registry write')
            original(path,payload)
        guard._write_marker=interrupted
        self.addCleanup(setattr,guard,'_write_marker',original)
        with self.assertRaises(OSError):guard.claim_consumption('cohort','a'*64,'b'*64)
        self.assertTrue((guard.CONSUMPTION_DIR/'active_claim.lock').is_dir())
        self.assertTrue((guard.CONSUMPTION_DIR/('outcome_'+'a'*64+'.json')).is_file())


if __name__=='__main__':unittest.main()
