from langchain.tools import tool
import requests 
# For online data #

from bs4 import BeautifulSoup 
#Tool for web scraping#

from tavily import TavilyClient 
#For Tool creation#

import os 
#For file management and imports#

from dotenv import load_dotenv
from rich import print
load_dotenv()

#   First Tool Using TAVILY_API_KEY#

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

#Loading the tavily key by calling the TavilyClient and assiging the TAVILY_API_KEY#


@tool 
#Tool Decorator to define a tool for web search using Tavily API#

def web_search(query : str) -> str:
    """
    Function to perform a web search for recent and reliable information on a topic using Tavily API.
    
    Args:
        query (str): The search query with str datatype.
        
    Returns:
        str: The search results in string format. [titles, links, and snippets of relevant information, urls, and other relevant data]
    """
    results = tavily.search(query=query,max_results=5)


    out = [] #Stores the results#

    for r in results['results']:
        #Accessing the 'RESULT key in the results dictonary'

         out.append(f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['content'][:300]}\n")

    return "\n-----\n".join(out) # .join() joins multiple results into a single string


@tool
def scrape_url(url: str) -> str:
    """
    Function to scrape the content of a given URL using BeautifulSoup. Basically it scrapes and returns clean text content of the webpage, removing scripts, styles, navigation, and footer elements for deeper reading.
    
    Args:
        url (str): The URL to scrape with str datatype.
        
    Returns:
        str: The scraped content in string format. [text content of the webpage]
    """
    try: 
        response = requests.get(url, timeout=8, headers={'User-Agent': 'Mozilla/5.0'})
        #Check if the request was successful (if there is no response for 8s then close it) pretending to be Mozilla/5.0#

        soup = BeautifulSoup(response.text, "html.parser")
        #response.text is the HTML content of the webpage, which is parsed using BeautifulSoup with the "html.parser" parser#

        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()  
            # Remove script, style, tags and all the other elements

            return soup.get_text(separator=" ", strip=True)[:3000]
            #Returns the cleaned text content of the webpage, with a maximum length of 3000 characters.

    except Exception as e:
            return f"Could not scrape the URL: {str(e)}"

print(scrape_url.invoke("https://economictimes.indiatimes.com/news/international/global-trends/why-everyone-is-talking-about-yesteryear-the-viral-book-anne-hathaway-bought-rights-to-before-it-was-published/articleshow/133173983.cms"))

   

