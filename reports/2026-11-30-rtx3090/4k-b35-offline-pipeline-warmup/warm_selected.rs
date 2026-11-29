use anyhow::{Result, ensure};
use victory_hle::known_pipelines as known;

fn main() -> Result<()> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    ensure!(args.len() == 3 && args[0] == "warm" && args[1] == "--these", "expected warm --these <indices>");
    let ids: Vec<usize> = args[2].split(',').map(str::parse).collect::<Result<_, _>>()?;
    ensure!((1..=40).contains(&ids.len()), "expected one to forty pipeline indices");
    victory_core::logging::init("info");
    let shaders = victory_core::Config::load()?.cache_subdir("shaders")?;
    let pipelines = shaders.with_file_name("pipelines");
    ensure!(pipelines.join("host-pipelines.bin").is_file(), "expected a seeded host library");
    known::use_library(shaders);
    known::make(&pipelines, &ids, |index, outcome| match outcome {
        None => println!("at {index}"),
        Some((ms, present)) => println!("made {index} {ms:.2} {}", u8::from(present)),
    });
    known::keep_library();
    Ok(())
}
