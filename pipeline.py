from Agent import build_reader_agent , build_search_agent , writer_chain , critic_chain
import time

def run_research_pipeline(topic : str) ->dict:

        state = {}

        #search agent working
        print("\n"+" ="*50)
        print("step 1 - search agent is working ...")
        print("="*50)


        search_agent = build_search_agent()
        search_result = search_agent.invoke({
            "messages":[("user", f"find recent, reliable and detailed information about {topic}")]

        })
        # raw Tavily output, with real titles + URLs
        tool_outputs = [m.content for m in search_result["messages"] if m.type == "tool"]
        state["search_results"] = "\n\n".join(tool_outputs)

        # state["search_results"] = search_result['messages'][-1].content

        print("\n search result" , state['search_results'])

        #step-2 reader agent

        print("\n"+" ="*50)
        print("step 1 - reader agent is working ...")
        print("="*50)
        
        reader_agent = build_reader_agent()
        reader_result = reader_agent.invoke({
        "messages": [("user",
        f"Based on the following search results about '{topic}', "
        f"pick the most relevant URL and scrape it for deeper content.\n\n"
        f"Search Results:\n{state['search_results']}"   # no [:800]
    )]
})

        reader_tool_outputs = [m.content for m in reader_result["messages"] if m.type == "tool"]
        state['scraped_content'] = "\n\n".join(reader_tool_outputs)
        # state['scraped_content'] = reader_result['messages'][-1].content
        print("\nScraped content:\n", state['scraped_content'])

        #step 3 - writer chain

        print("\n"+" ="*50)
        print("step 3 - Writer is drafting the report ...")
        print("="*50)


        research_combined = (
            f"SEARCH RESULT : \n{state['search_results'][:3000]}\n\n"
            f"DETAILED RESULT : \n{state['scraped_content'][:5000]}\n\n"
        )

        state["report"] = writer_chain.invoke({
            "topic":topic,
            "research":research_combined
        })

        print("\n Final Report\n",state['report'])

        #critic report

        
        print("\n"+" ="*50)
        print("step 4 - critic is reviewing the report ")
        print("="*50)

        
        state["feedback"] = critic_chain.invoke({
            "report":state['report']
        })

        print("\ncritic report\n", state['feedback'])
        return state

if __name__ == "__main__":
    topic = input("\n Enter a research topic : ")
    run_research_pipeline(topic)
