"""Run only the synthetic optional checks under a new ten-minute E4 budget."""
import time
from benchmarks.e33 import common,optional
from unittest.mock import patch

if __name__=="__main__":
    with patch.object(common,"DEADLINE",time.time()+600):
        optional.main()
