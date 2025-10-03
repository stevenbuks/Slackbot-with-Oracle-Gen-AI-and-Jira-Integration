# This is an automatically generated code sample.
# To make this code sample work in your Oracle Cloud tenancy,
# please replace the values for any parameters whose current values do not fit
# your use case (such as resource IDs, strings containing 'EXAMPLE' or 'unique_id', and
# boolean, number, and enum parameters with values not fitting your use case).

import oci
import json
from typing import List
import requests
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
import time

# Create a default config using DEFAULT profile in default location
# Refer to
# https://docs.cloud.oracle.com/en-us/iaas/Content/API/Concepts/sdkconfig.htm#SDK_and_CLI_Configuration_File
# for more info

# config = oci.config.from_file()

### Config and Initialization ###

## GenAI service Setup ##
config = {
    "user": "Enter ocid user id here",
    "key_file": "~/genAIKey.pem",
    "fingerprint": "Enter Fingerprint here",
    "tenancy": "ernter OCID Tenancy here,
    "region": "Enter Region here"
}

# Relevant Fields of Jira JSON data
JSONfields =[
    "key",
    "customfield_10500", 
    "customfield_10424",
    "customfield_12502",
    "customfield_10420",
    "customfield_10418",
    "customfield_10456",
    "customfield_10452",
    "customfield_12300",
    "customfield_12301",
    "customfield_10806",
    "customfield_10418",
    "customfield_10900",
    "customfield_10432",
    "customfield_13318",
    "customfield_10426",
    "customfield_10425"
]
SLACK_BOT_TOKEN = "Enter your API KEY HERE"
CHANNEL_ID = "Enter your Channel ID HERE"
client = WebClient(token=SLACK_BOT_TOKEN)
# Initialize service client with default config file
generative_ai_inference_client = oci.generative_ai_inference.GenerativeAiInferenceClient(
    config)

# Initialize the Message History List
msg_history: List[oci.generative_ai_inference.models.Message] = []


# Setup Model Config (Note: Commented characters can be enabled)
# See: https://docs.oracle.com/en-us/iaas/api/#/en/generative-ai-inference/20231130/ChatResult/Chat for API reference
model_config = oci.generative_ai_inference.models.GenericChatRequest(
    api_format="GENERIC", #COHERE #
    messages=msg_history,
    is_stream=False,
    # num_generations=2,
    # seed=2,
    # is_echo=True,
    top_k=-1,
    top_p=0.1,
    temperature=1,
    frequency_penalty=0.3,
    presence_penalty=0.3,
    # stop=["EXAMPLE--Value"],
    # log_probs=885,
    max_tokens=1000,
    # logit_bias="EXAMPLE-logitBias-Value",
    #
    #tool_choice=oci.generative_ai_inference.models.ToolChoiceFunction(
    #    type="FUNCTION",
    #    name="EXAMPLE-name-Value"),
    # tools=[
    #    oci.generative_ai_inference.models.FunctionDefinition(
    #        type="FUNCTION",
    #        name="EXAMPLE-name-Value",
    #        description="EXAMPLE-description-Value",
    #        parameters="EXAMPLE-parameters-Value")
    #]
)

MODEL_ID = "meta.llama-3.3-70b-instruct"
SYSTEM_PROMPT = """
You are an assistant whose job is to answer an engineer's questions about a Major Incident in a SaaS product.
 Below you will recieve Jira information.
 Use that to formulate your answer.
 """


### Functions ###
def parseJSON(fields):
  # Opening JSON file
    f = open('jiraDummy.json',)
    # returns JSON object as
    # a dictionary
    data = json.load(f)
    customData = []
    # Iterating through the json
    # list
    for i in data["fields"]:
        if i in fields:
         customData.append(data["fields"][i])
# Closing file
    f.close()
    return customData

def get_latest_message(channel_id, last_timestamp=None):
    try:
        response = client.conversations_history(channel=channel_id, limit=1)
        messages = response.get("messages", [])
        if messages:
            msg = messages[0]
            if not last_timestamp or msg['ts'] > last_timestamp:
                return msg['text'], msg['ts']
    except SlackApiError as e:
        print("Error fetching message:", e.response["error"])
    return None, last_timestamp


def send_to_slack(channel, message_text):
    try:
        client.chat_postMessage(
            channel=channel,
            text=message_text,
            blocks=[
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": message_text
                    }
                }
            ]
        )
        print("Message sent successfully.")
    except SlackApiError as e:
        print("Slack error:", e.response["error"])
    except Exception as e:
        print("Other error:", str(e))

""" Adds a message to the message history given a role & text content
    Role types: SYSTEM, USER, ASSISTANT, TOOL
    Input: Role, Text content
"""
def add_msg_history(role, text):
    # This could be enhanced to also support images. For now, this is just text content.
    msg_history.append(oci.generative_ai_inference.models.Message(role=role, content=[oci.generative_ai_inference.models.TextContent(text=text)]))
    return

""" Makes a request to the GenAI Chat endpoint & stores the value in the message history variable.
    Input: Input (User Input Message)
    Returns: Text content of LLM response
"""
def make_ai_request(input):
    # Add user input to message before making call
    add_msg_history(role="USER", text=input)

    # make request
    chat_response = generative_ai_inference_client.chat(
        chat_details=oci.generative_ai_inference.models.ChatDetails(
            compartment_id="Enter Compartment id HERE,
            serving_mode=oci.generative_ai_inference.models.OnDemandServingMode(
                serving_type="ON_DEMAND",
                model_id=MODEL_ID
            ),
            chat_request=model_config
        )
    )
    # print("### Chat Response ###")
    # print(chat_response.data)

    response_text = chat_response.data.chat_response.choices[0].message.content[0].text
    # Add to msg history
    add_msg_history(role="ASSISTANT", text=response_text)
    return response_text


""" A simple for loop, forcing a back and forth conversation with the LLM """
def conversation():
    last_ts = None
    print("Listening for new messages...")
    while True:
        user_input, last_ts = get_latest_message(CHANNEL_ID, last_ts)
        if user_input:
            print("Got message:", user_input)
            response = make_ai_request(user_input)
            send_to_slack(CHANNEL_ID, response)
        time.sleep(3)  # Poll every 3 seconds



# Main Function
def main():
    customData = parseJSON(JSONfields)
    # OPTIONAL: Add System Prompt
    print(customData)
    print("*******")
    print(SYSTEM_PROMPT)
    add_msg_history(role="SYSTEM", text=SYSTEM_PROMPT + str(customData))

    # Make LLM call
    #response = make_ai_request("Hello")

    # Print AI response
    #print(response)

    # Print Message history
    print(msg_history)

    # Clear message history
    #msg_history.clear()
    # Runs a conversation loop, comment out to disable
    conversation()

if __name__ == "__main__":
    main()
