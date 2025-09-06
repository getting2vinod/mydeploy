import os
import subprocess
from flask import Flask, request, jsonify
import json
from waitress import serve

app = Flask(__name__)

projectFolder = app.root_path + "/myprojects"
if os.environ.get("IN_DOCKER") == "true":
    projectFolder = "/myprojects"

with open('config.json', 'r') as f:
    config = json.load(f)
    print(f"PAT: {config['git']['token']}")

#             git -C /path/to/your/folder pull https://<PAT>@github.com/<username>/<repository>.git <branch> --force



@app.route("/deploy/<reponame>/<deploy_key>", methods=["POST", "GET"])
def deploy(reponame, deploy_key):
    try:
        if deploy_key == config['deploykey']:
            # Step 1: Pull latest code
            gitUrl = "https://" + config['git']['token'] + "@github.com/getting2vinod/" + reponame + ".git"
            if os.path.exists(projectFolder + "/.git"):
                git_cmd = ["git", "-C", projectFolder, "pull", gitUrl, "main", "--force"]
            else:
                 git_cmd = ["git", "clone", gitUrl, projectFolder]
            git_output = subprocess.check_output(git_cmd, stderr=subprocess.STDOUT).decode()       
            return jsonify({
                "status": "success",
                "git_output": git_output
            
            })
            return "Success", 200
        else:
            return "Bad Request", 400

    except subprocess.CalledProcessError as e:
        print (e.cmd)
        return jsonify({
            "status": "error",            
            "output": e.output.decode()
        }), 500

if __name__ == "__main__":
    #app.run(host="0.0.0.0", port=3000)
    serve(app, host='0.0.0.0', port=3000)

