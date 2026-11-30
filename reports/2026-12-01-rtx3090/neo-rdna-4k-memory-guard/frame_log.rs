use std::fs::File;
use std::io::{self, BufWriter, Write};
use std::path::Path;
use std::time::Instant;

pub(super) struct FrameLog {
    file: BufWriter<File>,
    start: Instant,
    last: Instant,
    drawn: u64,
    frame: u64,
    escort_clock: bool,
}

impl FrameLog {
    pub(super) fn open(now: Instant, drawn: u64) -> Option<Self> {
        let escort = std::env::var_os("VICTORY_FRAME_CSV");
        let escort_clock = escort.is_some();
        let path = escort.or_else(|| std::env::var_os("VICTORY_BENCH_CSV"))?;
        let path = Path::new(&path);
        Self::with_clock(path, now, drawn, escort_clock)
            .inspect_err(|error| {
                tracing::warn!(path = %path.display(), %error, "cannot create frame CSV");
            })
            .ok()
    }

    #[cfg(test)]
    fn create(path: &Path, now: Instant, drawn: u64) -> io::Result<Self> {
        Self::with_clock(path, now, drawn, false)
    }

    fn with_clock(path: &Path, now: Instant, drawn: u64, escort_clock: bool) -> io::Result<Self> {
        let mut file = BufWriter::new(File::create_new(path)?);
        if escort_clock {
            writeln!(file, "present_interval_us,draw_calls,utc_us")?;
        } else {
            writeln!(file, "frame,elapsed_ms,frame_ms,draws")?;
        }
        Ok(Self {
            file,
            start: now,
            last: now,
            drawn,
            frame: 0,
            escort_clock,
        })
    }

    pub(super) fn present(&mut self, now: Instant, drawn: u64) -> io::Result<()> {
        self.frame += 1;
        let elapsed = now.duration_since(self.start).as_secs_f64() * 1000.0;
        let ms = now.duration_since(self.last).as_secs_f64() * 1000.0;
        let draws = drawn.saturating_sub(self.drawn);
        if self.escort_clock {
            let utc = std::time::SystemTime::now()
                .duration_since(std::time::UNIX_EPOCH)
                .map_err(io::Error::other)?
                .as_micros();
            writeln!(self.file, "{},{draws},{utc}", now.duration_since(self.last).as_micros())?;
        } else {
            writeln!(self.file, "{},{elapsed:.3},{ms:.3},{draws}", self.frame)?;
        }
        if self.frame.is_multiple_of(16) {
            self.file.flush()?;
        }
        self.last = now;
        self.drawn = drawn;
        Ok(())
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::time::Duration;

    #[test]
    fn escort_log_records_present_deltas_draws_and_utc() {
        let dir = tempfile::tempdir().unwrap();
        let path = dir.path().join("escort.csv");
        let start = Instant::now();
        let mut log = FrameLog::with_clock(&path, start, 50, true).unwrap();
        log.present(start + Duration::from_micros(40_123), 57).unwrap();
        log.present(start + Duration::from_micros(82_000), 60).unwrap();
        drop(log);
        let csv = std::fs::read_to_string(path).unwrap();
        let mut rows = csv.lines();
        assert_eq!(rows.next(), Some("present_interval_us,draw_calls,utc_us"));
        for expected in [("40123", "7"), ("41877", "3")] {
            let row: Vec<_> = rows.next().unwrap().split(',').collect();
            assert_eq!((row[0], row[1]), expected);
            assert!(row[2].parse::<u64>().unwrap() > 0);
        }
        assert!(rows.next().is_none());
    }

    #[test]
    fn csv_records_intervals_and_draw_deltas_without_replacing_a_capture() {
        let dir = tempfile::tempdir().unwrap();
        let path = dir.path().join("frames.csv");
        let start = Instant::now();
        let mut log = FrameLog::create(&path, start, 10).unwrap();
        log.present(start + Duration::from_millis(12), 14).unwrap();
        log.present(start + Duration::from_millis(27), 19).unwrap();
        drop(log);
        assert!(FrameLog::create(&path, start, 10).is_err());
        let csv = std::fs::read_to_string(&path).unwrap();
        assert_eq!(
            csv,
            "frame,elapsed_ms,frame_ms,draws\n1,12.000,12.000,4\n2,27.000,15.000,5\n"
        );
    }
}
