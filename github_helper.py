import itertools
import logging
import os.path
import shutil
import subprocess
from os import chdir

# Remove all handlers associated with the root logger object.
for handler in logging.root.handlers[:]:
  logging.root.removeHandler(handler)
logging.basicConfig(
  level=logging.DEBUG,
  format="%(levelname)s:%(asctime)s:%(module)s:%(lineno)d %(message)s")

website_repos = {
  "hindutva": ["hindutva.github.io", "mantra-manuals", ],
  "become-hindu": ["become-hindu.github.io",  ],
  "sanskrit": ["sanskrit.github.io", ],
  "sanskrit-coders": ["sanskrit-coders.github.io"] ,
  "subhAshita": ["subhAShita.github.io", "subhaashita_py", "sanskrit-couchdb", "app_pratimAlA", "app_pratimAlA_scala", ] ,
  "vishvAsa": ["notes", "vishvAsa.github.io", "AgamaH", "AgamaH_vaiShNavaH", "AgamaH_brAhmaH", "AgamaH_shaivaH", "jyotiSham", "mImAMsA", "rahaShTippanyaH", "vedAH_Rk", "bhAShAntaram", "kalpAntaram", "kAvyam", "purANam", "purANam_vaiShNavam", "rAmAyaNam", "rAmAnujIyam", "mAdhvam", "mahAbhAratam", "notes", "sanskrit", "vedAH_sAma", "devaH", "kannaDa", "pALi", "tipiTaka", "vedAH_yajuH", "vishvAsa.github.io"],
  "vvasuki-git": ["vvasuki.github.io"],
  "xetram": ["xetram.github.io"]
}

reg_repos = {
  "sanskrit-coders": ["sanskrit_data", "autokey-scripts_sa", "db-interface", "chandas", "audio_utils", 
                      "sanskrit_data", "video_curation", "audio_curation", 
                      "curation_utils", "autokey-scripts_sa", 
                      "rss-feeds", "doc_curation", ],
  "sanskrit": ["ashtadhyayi_com_transforms", "raw_etexts_private", "telugu-texts",  "raw_etexts", "sanskrit-documents-dump",  "raw_etexts_english" ],
  "jyotisham":  ["jyotisham.github.io", "jyotisha"], 
  "indic-dict": ["stardict-sanskrit", "stardict-tibetan", "stardict-test", "stardict-index", "stardict-english", "stardict-sanskrit-vyAkaraNa", "stardict-sanskrit-kAvya", "stardict-hindi", "stardict-dictionary-updater", "stardict-sanskrit-student", "stardict-telugu", "stardict-malayalam", "stardict-pali", "stardict-ayurveda", "stardict-marathi", "stardict-tamil", "stardict-gujarati", "stardict-oriya", "stardict-bengali", "stardict-assamese", "stardict-panjabi", "stardict-sinhala", "stardict-prakrit", "stardict-kashmiri", "stardict-kannada", "stardict-divehi", "stardict-nepali", "stardict-urdu", "stardict-indic-update-aur", "StarDict-1", "SanskritDictionariesInstaller", "stardict", "jstardict", "sanDict", "pystardict", "dict-tools", "dict-curation", "indic-dict.github.io", "dsal-scraper", "osx-sanskrit", ],
  "indic-transliteration": ["indic_transliteration_py", "m17n-db-indic",  "sanskrit-fonts", "indic_transliteration_scala",  "sanscript.js"],
  "vvasuki-git": ["buildings", "jananANu", "misc-scala", "sysconf", 
                  "furniture", "misc-c", "rahah", "vlc-addons", 
                  "health", "misc-perl", "rahah-rare", 
                  "html-to-markdown", "misc-python", "step-install-packages", ],
  "hindu-comm": ["weblogs", "mail_stream_indology", "mags", "mail_stream_advaita-l", "samskrita", "bvparishat"],
  "ambuda-org": ["vidyut", "vidyullekha"]
}

GIT_BASE = "/home/vvasuki/gitland"


def force_site_rebuild():
  for group, repos in website_repos.items():
    for repo in repos:
      repo_path = os.path.join(GIT_BASE, group, repo)
      run_command(command=f'cd {repo_path}; git commit --allow-empty -m "Force rebuild of site"')


def run_command(command, check=False, cwd=None, shell=True):
  """Run a shell command and return the output."""
  result = subprocess.run(command, shell=shell, capture_output=True, text=True, check=check, cwd=cwd,)
  logging.info(f"{result}\nfrom {command}")
  if result.returncode != 0:
    logging.error(f"Command failed: {command}\n{result.stderr}")
  return result.stdout.strip()


def run_command_in_submodule_repos(command, sub_dirs=None):
  for dir in os.listdir(GIT_BASE):
    full_path = os.path.join(GIT_BASE, dir)
    for sub_dir in os.listdir(full_path):
      if sub_dirs is not None and sub_dir not in sub_dirs:
        continue
      logging.info(f"Processing {full_path}")
      # if sub_dir in ["tipiTaka"]:
      #   logging.info(f"Skipping {sub_dir}")
      #   continue
      full_path = os.path.join(GIT_BASE, dir, sub_dir)
      if not os.path.exists(os.path.join(full_path, ".gitmodules")):
        continue
      run_command(f"cd {full_path}; {command}")


def pull_all(sub_dirs=None):  
  command = "git pull --recurse-submodules"
  run_command_in_submodule_repos(command=command, sub_dirs=sub_dirs)

def fsck_all(sub_dirs=None):
  command = "git fsck"
  run_command_in_submodule_repos(command=command, sub_dirs=sub_dirs)

def unshallow_all(sub_dirs=None):
  command = "git submodule foreach -q --recursive 'git fetch --unshallow'"
  run_command_in_submodule_repos(command=command, sub_dirs=sub_dirs)

def set_submodule_branches(sub_dirs=None):
  command = "git submodule foreach -q --recursive 'git checkout -b $(git config -f $toplevel/.gitmodules submodule.$name.branch || echo master) || git checkout $(git config -f $toplevel/.gitmodules submodule.$name.branch || echo master)'"
  run_command_in_submodule_repos(command=command, sub_dirs=sub_dirs)
  command = "git submodule foreach -q --recursive 'git branch --set-upstream-to=origin/$(git config -f $toplevel/.gitmodules submodule.$name.branch || echo master) || git checkout $(git config -f $toplevel/.gitmodules submodule.$name.branch || echo master)'"
  run_command_in_submodule_repos(command=command, sub_dirs=sub_dirs)


def reclone_all_with_submods():
  for dir in os.listdir(GIT_BASE):
    full_path = os.path.join(GIT_BASE, dir)
    if dir in ["vishvAsa", "sanskrit-coders"]:
      logging.info(f"Skipping {full_path}")
      continue
    # if not dir in []:
    #   logging.info(f"Skipping {full_path}")
    #   continue
    sub_dirs = list(os.listdir(full_path))
    if dir in ["vishvAsa"]:
      sub_dirs = list(itertools.dropwhile(lambda x: x!="vedAH_Rk", sub_dirs))
    for sub_dir in sub_dirs:
      full_path = os.path.join(GIT_BASE, dir, sub_dir)
      if sub_dir in ["rahaShTippanyaH", "raw_etexts"] or not os.path.exists(os.path.join(full_path, ".gitmodules")):
        logging.info(f"Skipping {full_path}")
        continue
      logging.info(f"Processing {full_path}")
      os.chdir(full_path)
      origin_url = subprocess.run("git config --get remote.origin.url", capture_output=True, text=True, shell=True).stdout.strip()
      os.chdir(os.path.dirname(full_path))
      full_path_tmp = os.path.join(GIT_BASE, dir, sub_dir + "_tmp")
      shutil.rmtree(full_path_tmp, ignore_errors=True)
      clone_repo(origin_url, os.path.basename(full_path_tmp))
      for f in os.listdir(full_path):
        if str(f).split(".")[-1] in ["ipr", "iml", "iws"]:
          shutil.copy(os.path.join(full_path, f), full_path_tmp)
      run_command(command=f"rm -rf {full_path}; mv {full_path_tmp} {full_path}", check=True)


def clone_repo(origin_url, dest_path):
  os.makedirs(os.path.dirname(dest_path), exist_ok=True)
  default_branch_options = ["master", "main"]
  for default_branch in default_branch_options:
    try:
      command = f"git clone --recurse-submodules -b {default_branch} {origin_url} {dest_path}"
      run_command(command=command, check=True)
      break
    except subprocess.CalledProcessError as e:
      logging.error(f"Failed with {default_branch}.", 'utf-8')


def clone_all_with_submods(groups=None, repos=None):
  def _clone_all_in_dict(repo_dict):
    for group, repos in repo_dict.items():
      if groups is not None and group not in groups:
        continue
      for repo in repos:
        if repos is not None and repo not in repos:
          continue
        full_path = os.path.join(GIT_BASE, group, repo)
        origin_url = f"https://github.com/{group}/{repo}.git"
        if group == "vvasuki-git":
          full_path = full_path.replace("gitland/vvasuki/", "gitlandl/vvasuki-git/")
          origin_url = origin_url.replace("-git", "")
        elif group == "indic-dict":
          if repo.startswith("stardict-") and repo != "stardict-dictionary-updater":
            full_path = full_path.replace("stardict-", "stardict/stardict-")
        if os.path.exists(full_path):
          logging.info("Skipping " + full_path)
          continue
        clone_repo(origin_url=origin_url, dest_path=full_path)
  _clone_all_in_dict(repo_dict=website_repos)
  _clone_all_in_dict(repo_dict=reg_repos)



def get_modified_files():
  """Get the list of modified files."""
  return run_command("git ls-files -m").splitlines()


def add_commit_push(files):
  """Stage, commit, and push a batch of files."""
  if not files:
    return
  file_list = " ".join(files)
  run_command(f"git add {file_list}")
  commit_message = f"Batch commit for files {files[0]} to {files[-1]}"
  run_command(f"git commit -m '{commit_message}'")
  run_command("git push", check=True)


def batch_and_push_modified(dir_path):
  # Set the number of files to process per batch
  BATCH_SIZE = 100
  MAX_SIZE_MB = 99
  os.chdir(dir_path)
  logging.info(f"Processing {dir_path}")
  run_command("git reset")
  modified_files = get_modified_files()

  filtered_files = [file for file in modified_files if os.path.getsize(os.path.join(dir_path, file)) <= MAX_SIZE_MB * 1024 * 1024]
  logging.info(f"Got {len(modified_files)} modified files; filtered to {len(filtered_files)} files below {MAX_SIZE_MB} MB.")
  batch = []

  for file in filtered_files:
    batch.append(file)
    if len(batch) == BATCH_SIZE:
      add_commit_push(batch)
      batch = []

  # Process any remaining files
  if batch:
    add_commit_push(batch)

def push_commits_one_by_one(repo_path, remote_name=None, branch_name=None, dry_run=False, no_confirm=False):
  """
  Finds pending commits in a repository or submodule and pushes them one by one.

  Args:
      repo_path (str): The local file system path to the Git repository OR a submodule within a repository.
      remote_name (str, optional): The name of the remote to push to. Defaults to auto-detection.
      branch_name (str, optional): The name of the branch. Defaults to the current branch.
      dry_run (bool, optional): If True, logs the commands without executing them.
      no_confirm (bool, optional): If True, pushes all commits without asking for confirmation.

  Returns:
      bool: True if successful, False otherwise.
  """
  # 1. More Robust Validation: Works for both standard repos and submodules.
  if not os.path.isdir(repo_path):
    logging.error("Provided path '%s' is not a valid directory.", repo_path)
    return False

  # 'git rev-parse --is-inside-work-tree' is the correct way to check if a directory
  # is part of any Git repository, including being a submodule.
  validation_result = run_command(['git', 'rev-parse', '--is-inside-work-tree'], cwd=repo_path, shell=False)
  if validation_result != 'true':
    logging.error("Provided path '%s' is not a Git repository or submodule.", repo_path)
    return False

  logging.info("Operating in repository: %s", os.path.abspath(repo_path))

  # 2. Auto-detect branch and remote (This logic works correctly inside a submodule)
  if not branch_name:
    branch_name = run_command(['git', 'rev-parse', '--abbrev-ref', 'HEAD'], cwd=repo_path, shell=False)
    if not branch_name or branch_name == 'HEAD':
      logging.error("Could not determine current branch or repository is in a detached HEAD state.")
      return False

  if not remote_name:
    remote_name = run_command(['git', 'config', f'branch.{branch_name}.remote'], cwd=repo_path, shell=False)
    if not remote_name:
      logging.warning("Could not determine a remote for branch '%s'. Defaulting to 'origin'.", branch_name)
      remote_name = 'origin'

  logging.info("Target: Pushing to branch '%s' on remote '%s'", branch_name, remote_name)

  # 3. Get the list of pending commits (This logic works correctly inside a submodule)
  # Ensure the remote is fetched to get an accurate comparison point
  logging.info("Fetching remote '%s' to ensure refs are up to date...", remote_name)
  run_command(['git', 'fetch', remote_name], cwd=repo_path, shell=False)

  remote_branch_ref = f'{remote_name}/{branch_name}'
  commit_hashes_str = run_command(['git', 'rev-list', f'{remote_branch_ref}..{branch_name}'], cwd=repo_path, shell=False)

  if commit_hashes_str is None:
    logging.warning("Could not find remote branch '%s'. Assuming all local commits are pending.", remote_branch_ref)
    commit_hashes_str = run_command(['git', 'rev-list', '--reverse', branch_name], cwd=repo_path, shell=False)
    commit_hashes = commit_hashes_str.splitlines() if commit_hashes_str else []
  else:
    commit_hashes = commit_hashes_str.splitlines()[::-1] if commit_hashes_str else []

  if not commit_hashes:
    logging.info("Branch '%s' is up to date with '%s'. Nothing to push.", branch_name, remote_branch_ref)
    return True

  total_commits = len(commit_hashes)
  logging.info("Found %d pending commit(s).", total_commits)

  # 4. Iterate and push each commit
  for i, commit_hash in enumerate(commit_hashes):
    commit_msg = run_command(['git', 'log', '-1', '--pretty=%s', commit_hash], cwd=repo_path, shell=False)

    logging.info("-" * 70)
    logging.info("(%d/%d) Commit: %s", i + 1, total_commits, commit_hash[:12])
    logging.info("  Message: %s", commit_msg)

    push_command = ['git', 'push', remote_name, f'{commit_hash}:{branch_name}']

    if dry_run:
      logging.info("  [DRY RUN] Would execute: %s", ' '.join(push_command))
      continue

    if not no_confirm:
      response = input("  Push this commit? [Y/n/q] ").lower()
      if response == 'q':
        logging.info("Aborting push operation.")
        return False
      if response == 'n':
        logging.info("Skipping commit.")
        continue
      if response not in ('y', ''):
        logging.warning("Invalid response. Skipping commit.")
        continue

    logging.info("  Pushing...")
    push_result = run_command(push_command, cwd=repo_path, shell=False)
    if push_result is None:
      logging.error("Failed to push commit %s. Aborting.", commit_hash[:12])
      return False

    logging.info("  Successfully pushed.")

  logging.info("-" * 70)
  logging.info("All pending commits have been pushed successfully.")
  return True



def update_workflow_files(source_dir, file_path, base_dir="/home/vvasuki/gitland/vishvAsa"):
  os.chdir(base_dir)
  src_file = os.path.join(source_dir, file_path)
  for entry in os.listdir('.'):
    if os.path.isdir(entry) and entry != source_dir:
      target_file = os.path.join(entry, file_path)
      target_dir = os.path.dirname(target_file)
      content_dir = os.path.join(entry, "content/.github/workflows")
      if os.path.isdir(target_dir) and os.path.isdir(content_dir):
        try:
          shutil.copy2(src_file, target_file)
          print(f"Copied to {target_file}")
        except Exception as e:
          print(f"Failed to copy to {target_file}: {e}")


def run_command_in_subdirs_with_content_mod(  command):
  base_dir="/home/vvasuki/gitland/vishvAsa"
  os.chdir(base_dir)
  for entry in os.listdir('.'):
    if os.path.isdir(entry):
      target_dir = os.path.join(entry, "content/.github/workflows")
      if os.path.isdir(target_dir):
        run_command(command=command % entry, check=True)


def run_command_in_subdirs_without_content_mod(  command):
  base_dir="/home/vvasuki/gitland/vishvAsa"
  os.chdir(base_dir)
  for entry in os.listdir('.'):
    if os.path.isdir(entry):
      target_dir = os.path.join(entry, "content/.github/workflows")
      if not os.path.isdir(target_dir):
        run_command(command=command % entry, check=True)



if __name__ == '__main__':
  pass
  # set_submodule_branches(sub_dirs=["AgamaH_brAhmaH", "AgamaH_shaivaH"])
  # set_submodule_branches(sub_dirs=["raw_etexts"])
  # run_command_in_subdirs_without_content_mod("ls %s")
  # run_command_in_subdirs_with_content_mod(command="gh api -X PATCH /repos/vishvAsa/%s -F default_branch=content")
  # run_command_in_subdirs_with_content_mod(command="rm %s/.github/workflows/index_pages.yml")
  push_commits_one_by_one(repo_path="/home/vvasuki/gitland/vishvAsa/rAmAnujIyam/content", no_confirm=True)
  
  
  # update_workflow_files(source_dir="vedAH_Rk", file_path=".github/workflows/build.yml")
  # batch_and_push_modified("/home/vvasuki/gitland/sanskrit/raw_etexts")
  # clone_all_with_submods(groups=["xetram"])
  # fsck_all()
  # pull_all()
  # reclone_all_with_submods()
  # unshallow_all()
  # reclone_all()