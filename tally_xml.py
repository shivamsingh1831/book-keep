"""
<ENVELOPE>
    <HEADER>
        <VERSION>1</VERSION>
        <TALLYREQUEST>Export</TALLYREQUEST>
        <TYPE>Data</TYPE>
        <ID>GetLastEnterVchid</ID>
    </HEADER>
    <BODY>
        <DESC>
            <STATICVARIABLES>
                <SVEXPORTFORMAT>$$SysName:XML</SVEXPORTFORMAT>
                <SVENABLEHTTPLOG>Yes</SVENABLEHTTPLOG>
        </STATICVARIABLES>
        <TDL>
        <TDLMESSAGE>
       
                <REPORT Name="GetLastEnterVchid">
                    <FORM>GetLastEnterVchid</FORM>
                </REPORT>
                <FORM Name="GetLastEnterVchid">
                <PART>GetLastEnterVchid</PART>   
                </FORM>
                <PART Name="GetLastEnterVchid">
                <LINE>GetLastEnterVchid</LINE>
                <SCROLLED>Vertical</SCROLLED>
                </PART>
                <LINE Name="GetLastEnterVchid">
                    <FIELD>SimpleField</FIELD>
                    <LOCAL>Field:SimpleField:Setas:$$CollectionField:$Guid:(-1):HostAllVouchers</LOCAL>
                    <LOCAL>Field:SimpleField:XMLTAG:LASTGUID</LOCAL>
                </LINE>
                <COLLECTION Name="HostAllVouchers">
                    <TYPE>Vouchers</TYPE>
                    <BELONGSTO>Yes</BELONGSTO>
                </COLLECTION>
           
        </TDLMESSAGE>
        </TDL>
         </DESC>
    </BODY>
</ENVELOPE>
"""